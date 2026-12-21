/**
 * @file wifi_prov.cpp
 * @brief WiFi Provisioning + Captive Portal implementation for ESP32-S3 (v2).
 *
 * Ported cleanly from Smart_power_outlet_PIO v1 (ESP32-only, no legacy ESP8266 paths).
 */

#include "wifi_prov.h"
#include "debug_log.h"

#include <DNSServer.h>
#include <Preferences.h>
#include <WebServer.h>
#include <WiFi.h>

static wifi_connected_cb_t    s_connected_cb    = nullptr;
static wifi_disconnected_cb_t s_disconnected_cb = nullptr;

static Preferences  s_prefs;
static WebServer    s_prov_server(80);
static DNSServer    s_dns;

static bool          s_connected        = false;
static bool          s_ap_mode          = false;
static bool          s_has_credentials  = false;
static unsigned long s_connect_start_ms = 0;

static const char *PREF_KEY_SSID = "ssid";
static const char *PREF_KEY_PASS = "pass";

static const char PROV_HTML[] PROGMEM = R"rawliteral(
<!DOCTYPE html>
<html>
<head>
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta charset="utf-8">
  <title>Smart Power Outlet v2 - WiFi Setup</title>
  <style>
    body { font-family: sans-serif; background: #0f172a; color: #f8fafc; padding: 24px; }
    .card { max-width: 420px; margin: auto; background: #1e293b;
            padding: 22px; border-radius: 12px;
            box-shadow: 0 8px 24px rgba(0,0,0,0.35); }
    h2 { text-align: center; margin-top: 0; color: #38bdf8; }
    p  { text-align: center; font-size: 13px; color: #94a3b8; }
    input { width: 100%; padding: 12px; margin: 8px 0;
            border: 1px solid #334155; border-radius: 8px;
            background: #0f172a; color: #f8fafc; box-sizing: border-box; }
    button { width: 100%; padding: 12px; background: #0284c7;
             color: #fff; border: none; border-radius: 8px;
             font-size: 16px; font-weight: bold; cursor: pointer; margin-top: 6px; }
    button:hover { background: #0369a1; }
  </style>
</head>
<body>
  <div class="card">
    <h2>&#128268; SmartOutlet v2 WiFi</h2>
    <p>ESP32-S3 | 3-CH 10A/250VAC | PZEM-004T</p>
    <form method="POST" action="/">
      <input name="ssid" placeholder="SSID (Tên WiFi 2.4GHz)" required>
      <input name="pass" placeholder="Password" type="password">
      <button type="submit">Lưu &amp; Kết nối</button>
    </form>
  </div>
</body>
</html>
)rawliteral";

static const char SAVED_HTML[] PROGMEM = R"rawliteral(
<!DOCTYPE html>
<html>
<body style="font-family:sans-serif;text-align:center;padding:40px;background:#0f172a;color:#f8fafc;">
  <h3 style="color:#4ade80;">&#10003; Đã lưu cấu hình WiFi!</h3>
  <p>Thiết bị đang khởi động lại và kết nối WiFi...</p>
</body>
</html>
)rawliteral";

static bool prefs_load_credentials(char *ssid, size_t ssid_len,
                                   char *pass, size_t pass_len)
{
    s_prefs.begin(WIFI_PROV_NAMESPACE, /*readOnly=*/ true);
    String stored_ssid = s_prefs.getString(PREF_KEY_SSID, "");
    String stored_pass = s_prefs.getString(PREF_KEY_PASS, "");
    s_prefs.end();

    if (stored_ssid.length() == 0) {
        return false;
    }

    strlcpy(ssid, stored_ssid.c_str(), ssid_len);
    strlcpy(pass, stored_pass.c_str(), pass_len);
    LOGF("[wifi_prov] Loaded credentials: ssid='%s'\n", ssid);
    return true;
}

static void prefs_save_credentials(const char *ssid, const char *pass)
{
    s_prefs.begin(WIFI_PROV_NAMESPACE, /*readOnly=*/ false);
    s_prefs.putString(PREF_KEY_SSID, ssid);
    s_prefs.putString(PREF_KEY_PASS, pass);
    s_prefs.end();
    LOGF("[wifi_prov] Saved credentials: ssid='%s'\n", ssid);
}

static void http_handle_get()
{
    s_prov_server.send(200, "text/html", PROV_HTML);
}

static void http_handle_post()
{
    String ssid = s_prov_server.arg("ssid");
    String pass = s_prov_server.arg("pass");

    if (ssid.length() == 0) {
        s_prov_server.send(400, "text/plain", "SSID missing");
        return;
    }

    LOGF("[wifi_prov] Received new credentials: ssid='%s'\n", ssid.c_str());
    prefs_save_credentials(ssid.c_str(), pass.c_str());

    s_prov_server.send(200, "text/html", SAVED_HTML);
    delay(1500);
    ESP.restart();
}

static void http_handle_captive()
{
    s_prov_server.sendHeader("Location", "http://192.168.4.1/", true);
    s_prov_server.send(302, "text/plain", "");
}

static void switch_to_ap_mode()
{
    if (s_ap_mode) return;

    LOGF("[wifi_prov] Switching to AP Captive Portal, SSID='%s'...\n", WIFI_PROV_AP_SSID);
    WiFi.disconnect(true);
    delay(100);
    WiFi.mode(WIFI_AP);
    WiFi.softAP(WIFI_PROV_AP_SSID);

    s_dns.start(53, "*", WiFi.softAPIP());
    s_prov_server.on("/", HTTP_GET, http_handle_get);
    s_prov_server.on("/", HTTP_POST, http_handle_post);
    s_prov_server.onNotFound(http_handle_captive);
    s_prov_server.begin();

    s_ap_mode = true;
    LOGF("[wifi_prov] AP active at http://192.168.4.1 (SSID: %s)\n", WIFI_PROV_AP_SSID);
}

void wifi_prov_start(wifi_connected_cb_t connected_cb,
                     wifi_disconnected_cb_t disconnected_cb)
{
    s_connected_cb    = connected_cb;
    s_disconnected_cb = disconnected_cb;

    char ssid[33] = {0};
    char pass[65] = {0};
    s_has_credentials = prefs_load_credentials(ssid, sizeof(ssid), pass, sizeof(pass));

    if (s_has_credentials) {
        LOGF("[wifi_prov] Connecting STA to '%s'...\n", ssid);
        WiFi.mode(WIFI_STA);
        WiFi.setAutoReconnect(true);
        WiFi.begin(ssid, pass);
        s_connect_start_ms = millis();
        s_ap_mode = false;
    } else {
        LOGLN("[wifi_prov] No WiFi credentials in NVS -> starting AP Captive Portal...");
        switch_to_ap_mode();
    }
}

void wifi_prov_loop()
{
    if (s_has_credentials && !s_ap_mode) {
        if (WiFi.status() == WL_CONNECTED) {
            if (!s_connected) {
                s_connected = true;
                LOGF("[wifi_prov] Connected! IP=%s RSSI=%d dBm\n",
                     WiFi.localIP().toString().c_str(), WiFi.RSSI());
                if (s_connected_cb) s_connected_cb();
            }
        } else {
            if (s_connected) {
                s_connected = false;
                LOGLN("[wifi_prov] Disconnected! Attempting reconnect...");
                if (s_disconnected_cb) s_disconnected_cb();
                WiFi.reconnect();
                s_connect_start_ms = millis();
            } else if (millis() - s_connect_start_ms >= WIFI_FAILOVER_TIMEOUT_MS) {
                LOGLN("[wifi_prov] STA timeout -> switching to AP Captive Portal...");
                switch_to_ap_mode();
            }
        }
    }

    if (s_ap_mode) {
        s_dns.processNextRequest();
        s_prov_server.handleClient();
    }
}

void wifi_prov_erase_credentials()
{
    LOGLN("[wifi_prov] Erasing WiFi credentials from NVS...");
    s_prefs.begin(WIFI_PROV_NAMESPACE, /*readOnly=*/ false);
    s_prefs.remove(PREF_KEY_SSID);
    s_prefs.remove(PREF_KEY_PASS);
    s_prefs.end();
    LOGLN("[wifi_prov] WiFi credentials erased.");
}

bool wifi_prov_is_connected()
{
    return s_connected && (WiFi.status() == WL_CONNECTED);
}

bool wifi_prov_is_ap_mode()
{
    return s_ap_mode;
}

String wifi_prov_get_ip()
{
    return s_ap_mode ? WiFi.softAPIP().toString() : WiFi.localIP().toString();
}
