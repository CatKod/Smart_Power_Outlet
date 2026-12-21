/**
 * @file main.cpp
 * @brief Smart Power Outlet v2 — Full Feature Firmware (ESP32-S3-WROOM-1-N16R8)
 *
 * Ported & upgraded from Smart_power_outlet_PIO v1 onto SmartOutlet_v2 PCB (Gate 8):
 *   1. Safety-First Boot: ALL 3 relays (GPIO4/5/6) ALWAYS start OFF (LOW)
 *   2. PZEM-004T v3.0 UART1 (GPIO17/18) + Software Over-Current Trip (>= 10.5 A for 1s)
 *   3. WiFi Provisioning + Captive Portal (NVS Preferences, 15s failover -> AP "O_Dien_Thong_Minh")
 *   4. MQTT Control & Telemetry (PubSubClient):
 *        - Legacy v1 compatible: home/socket/cmd, home/socket/status, home/socket/provisioning
 *        - Native v2 3-Channel:  home/socket/ch{1..3}/cmd, home/socket/ch{1..3}/status, home/socket/all/cmd
 *        - Telemetry & Safety:   home/socket/telemetry (JSON 5s), home/socket/safety (JSON trip alert)
 *   5. Local Web Dashboard (port 80 in STA mode): Live telemetry, 3-CH controls, /api/status, /api/relay
 *   6. I2C Expansion Bus (J_I2C: GPIO8 SDA, GPIO9 SCL) auto-scanner
 *   7. BOOT Button (SW2 / GPIO0): short press toggles CH1; hold >= 3s turns ALL OFF + resets WiFi NVS
 *   8. Interactive Serial CLI (115200 bps) for bench bring-up
 */

#include <Arduino.h>
#include <Preferences.h>
#include <PubSubClient.h>
#include <WebServer.h>
#include <WiFi.h>
#include <Wire.h>

#include "board_pins_v2.h"
#include "debug_log.h"
#include "pzem004t_v3.h"
#include "wifi_prov.h"

#if __has_include("secrets.h")
  #include "secrets.h"
#else
  #pragma message("include/secrets.h not found — using placeholder MQTT defaults from secrets.h.example")
  #define MQTT_HOST      "mqtt.toolhub.app"
  #define MQTT_PORT      1883
  #define MQTT_USERNAME  ""
  #define MQTT_PASSWORD  ""
  #define MQTT_CLIENT_ID "smart_outlet_v2_01"
#endif

#ifndef MQTT_CLIENT_ID
  #define MQTT_CLIENT_ID "smart_outlet_v2_01"
#endif

using namespace BoardV2;

// ============================================================================
// MQTT Topics (v1 compatible + v2 3-channel & telemetry)
// ============================================================================
static const char *TOPIC_V1_CMD    = "home/socket/cmd";
static const char *TOPIC_V1_STATUS = "home/socket/status";
static const char *TOPIC_PROV      = "home/socket/provisioning";
static const char *TOPIC_ALL_CMD   = "home/socket/all/cmd";
static const char *TOPIC_TELEMETRY = "home/socket/telemetry";
static const char *TOPIC_SAFETY    = "home/socket/safety";
static const char *TOPIC_CH_CMD[RELAY_COUNT] = {
    "home/socket/ch1/cmd", "home/socket/ch2/cmd", "home/socket/ch3/cmd"
};
static const char *TOPIC_CH_STATUS[RELAY_COUNT] = {
    "home/socket/ch1/status", "home/socket/ch2/status", "home/socket/ch3/status"
};

// ============================================================================
// Timing & Storage Constants
// ============================================================================
constexpr uint32_t RESET_BTN_HOLD_MS          = 3000; // Match v1: hold 3s to erase WiFi
constexpr uint32_t MQTT_RECONNECT_INTERVAL_MS = 5000;
constexpr uint32_t PZEM_POLL_INTERVAL_MS      = 1000;
constexpr uint32_t TELEMETRY_INTERVAL_MS      = 5000;
static const char *NVS_RELAY_NAMESPACE        = "relay";

// ============================================================================
// Global State
// ============================================================================
static WiFiClient   s_wifi_client;
static PubSubClient s_mqtt(s_wifi_client);
static WebServer    s_dash_server(80);
static Preferences  s_relay_prefs;
static Pzem004tV3   s_pzem(Serial1, PIN_PZEM_RX, PIN_PZEM_TX, PZEM_ADDR);

static bool        s_dash_started        = false;
static bool        s_relay_state[RELAY_COUNT] = { false, false, false };
static bool        s_overcurrent_latched = false;
static uint32_t    s_overcurrent_start_ms = 0;
static uint32_t    s_last_mqtt_attempt_ms = 0;
static uint32_t    s_last_pzem_poll_ms    = 0;
static uint32_t    s_last_telemetry_ms    = 0;
static PzemReading s_reading;

static uint8_t     s_i2c_addrs[16] = {0};
static uint8_t     s_i2c_count     = 0;

// Reset/BOOT button state
static bool     s_btn_pressed    = false;
static uint32_t s_btn_press_ms   = 0;

// ============================================================================
// Embedded Local Web Dashboard (STA mode, zero external CDN dependencies)
// ============================================================================
static const char DASH_HTML[] PROGMEM = R"rawliteral(
<!DOCTYPE html>
<html>
<head>
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta charset="utf-8">
  <title>Smart Power Outlet v2</title>
  <style>
    body{font-family:system-ui,sans-serif;background:#0b1120;color:#e2e8f0;margin:0;padding:16px}
    .wrap{max-width:540px;margin:auto}
    h1{font-size:20px;color:#38bdf8;margin:0 0 4px}
    .sub{font-size:12px;color:#94a3b8;margin-bottom:14px}
    .card{background:#1e293b;border-radius:12px;padding:16px;margin-bottom:12px;box-shadow:0 4px 14px rgba(0,0,0,.3)}
    .grid{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}
    .m{background:#0f172a;border-radius:8px;padding:10px;text-align:center}
    .mv{font-size:20px;font-weight:700;color:#f8fafc}
    .ml{font-size:11px;color:#94a3b8;margin-top:2px}
    .row{display:flex;justify-content:space-between;align-items:center;padding:8px 0;border-bottom:1px solid #334155}
    .row:last-child{border-bottom:none}
    button{border:none;border-radius:8px;padding:9px 16px;font-weight:700;cursor:pointer;font-size:14px}
    .on{background:#16a34a;color:#fff}.off{background:#475569;color:#e2e8f0}
    .danger{background:#dc2626;color:#fff;width:100%;margin-top:8px}
    .trip{background:#7f1d1d;border:1px solid #ef4444;color:#fecaca;padding:12px;border-radius:8px;margin-bottom:12px;display:none}
  </style>
</head>
<body>
<div class="wrap">
  <h1>&#9889; Smart Power Outlet v2</h1>
  <div class="sub" id="meta">ESP32-S3-N16R8 | Loading...</div>
  <div class="trip" id="tripBox">
    <strong>&#9888; OVER-CURRENT TRIP (&ge; 10.5 A)!</strong> All 3 relays locked OFF.
    <button class="danger" onclick="clearTrip()">Clear Trip Latch</button>
  </div>
  <div class="card">
    <div class="grid">
      <div class="m"><div class="mv" id="v">--</div><div class="ml">Voltage (V)</div></div>
      <div class="m"><div class="mv" id="i">--</div><div class="ml">Current (A)</div></div>
      <div class="m"><div class="mv" id="p">--</div><div class="ml">Power (W)</div></div>
      <div class="m"><div class="mv" id="e">--</div><div class="ml">Energy (Wh)</div></div>
      <div class="m"><div class="mv" id="f">--</div><div class="ml">Freq (Hz)</div></div>
      <div class="m"><div class="mv" id="pf">--</div><div class="ml">Power Factor</div></div>
    </div>
  </div>
  <div class="card">
    <div class="row"><span><strong>CH1</strong> (J2 — GPIO4)</span><button id="b1" class="off" onclick="tog(1)">OFF</button></div>
    <div class="row"><span><strong>CH2</strong> (J3 — GPIO5)</span><button id="b2" class="off" onclick="tog(2)">OFF</button></div>
    <div class="row"><span><strong>CH3</strong> (J4 — GPIO6)</span><button id="b3" class="off" onclick="tog(3)">OFF</button></div>
    <button class="danger" onclick="allOff()">ALL RELAYS OFF</button>
  </div>
</div>
<script>
async function refresh(){
  try{
    const d=await(await fetch('/api/status')).json();
    document.getElementById('meta').textContent=`IP ${d.ip} | RSSI ${d.rssi} dBm | MQTT ${d.mqtt?'OK':'OFF'} | I2C ${d.i2c_count} dev`;
    document.getElementById('tripBox').style.display=d.trip?'block':'none';
    document.getElementById('v').textContent=d.pzem_ok?d.v.toFixed(1):'--';
    document.getElementById('i').textContent=d.pzem_ok?d.i.toFixed(3):'--';
    document.getElementById('p').textContent=d.pzem_ok?d.p.toFixed(1):'--';
    document.getElementById('e').textContent=d.pzem_ok?d.e.toFixed(0):'--';
    document.getElementById('f').textContent=d.pzem_ok?d.f.toFixed(1):'--';
    document.getElementById('pf').textContent=d.pzem_ok?d.pf.toFixed(2):'--';
    for(let k=1;k<=3;k++){
      const b=document.getElementById('b'+k);
      const on=!!d.ch[k-1];
      b.textContent=on?'ON':'OFF'; b.className=on?'on':'off';
    }
  }catch(e){}
}
async function tog(ch){await fetch(`/api/relay?ch=${ch}&state=toggle`,{method:'POST'});refresh();}
async function allOff(){await fetch('/api/relay?ch=all&state=off',{method:'POST'});refresh();}
async function clearTrip(){await fetch('/api/clear_trip',{method:'POST'});refresh();}
refresh(); setInterval(refresh, 1500);
</script>
</body>
</html>
)rawliteral";

// ============================================================================
// Forward Declarations
// ============================================================================
static void publish_relay_status(uint8_t ch);
static void publish_all_status();
static void publish_telemetry();
static String build_status_json();

// ============================================================================
// Relay & NVS Helpers (Safety-first: ALWAYS OFF on boot!)
// ============================================================================
static void save_relay_mask_nvs()
{
    uint8_t mask = 0;
    for (uint8_t i = 0; i < RELAY_COUNT; ++i) {
        if (s_relay_state[i]) mask |= (1u << i);
    }
    s_relay_prefs.begin(NVS_RELAY_NAMESPACE, /*readOnly=*/ false);
    s_relay_prefs.putUChar("last_mask", mask);
    s_relay_prefs.end();
}

static void relay_set(uint8_t ch, bool on)
{
    if (ch >= RELAY_COUNT) return;
    if (on && s_overcurrent_latched) {
        LOGLN("[safety] Blocked ON command: over-current trip is latched!");
        return;
    }
    s_relay_state[ch] = on;
    digitalWrite(RELAY_PINS[ch], on ? RELAY_ACTIVE_LEVEL : RELAY_INACTIVE_LEVEL);
    save_relay_mask_nvs();
    publish_relay_status(ch);
    LOGF("[relay] CH%u (GPIO%u) -> %s\n", ch + 1, RELAY_PINS[ch], on ? "ON" : "OFF");
}

static void relay_set_all(bool on)
{
    for (uint8_t i = 0; i < RELAY_COUNT; ++i) {
        relay_set(i, on);
    }
}

static void trigger_overcurrent_trip(float current_a)
{
    s_overcurrent_latched = true;
    for (uint8_t i = 0; i < RELAY_COUNT; ++i) {
        s_relay_state[i] = false;
        digitalWrite(RELAY_PINS[i], RELAY_INACTIVE_LEVEL);
    }
    save_relay_mask_nvs();
    publish_all_status();

    LOGF("[SAFETY TRIP!] Current %.3f A >= %.1f A -> ALL 3 RELAYS FORCED OFF!\n",
         current_a, OVERCURRENT_TRIP_A);

    if (s_mqtt.connected()) {
        char alert[128];
        snprintf(alert, sizeof(alert),
                 "{\"event\":\"overcurrent_trip\",\"current_a\":%.3f,\"limit_a\":%.1f}",
                 current_a, OVERCURRENT_TRIP_A);
        s_mqtt.publish(TOPIC_SAFETY, alert, /*retained=*/ false);
    }
}

// ============================================================================
// I2C Bus Scanner (J_I2C: GPIO8 SDA, GPIO9 SCL)
// ============================================================================
static void scan_i2c_bus()
{
    s_i2c_count = 0;
    LOGF("[i2c] Scanning J_I2C (SDA=GPIO%u, SCL=GPIO%u)...\n", PIN_I2C_SDA, PIN_I2C_SCL);
    for (uint8_t addr = 0x08; addr <= 0x77; ++addr) {
        Wire.beginTransmission(addr);
        if (Wire.endTransmission() == 0) {
            if (s_i2c_count < sizeof(s_i2c_addrs)) {
                s_i2c_addrs[s_i2c_count++] = addr;
            }
            LOGF("  - Device found at 0x%02X\n", addr);
        }
    }
    if (s_i2c_count == 0) {
        LOGLN("  (No I2C device attached on J_I2C)");
    }
}

// ============================================================================
// JSON Builder (shared by MQTT Telemetry & Local Web Dashboard)
// ============================================================================
static String build_status_json()
{
    char buf[384];
    snprintf(buf, sizeof(buf),
             "{\"hw\":\"%s\",\"ip\":\"%s\",\"rssi\":%d,\"mqtt\":%s,"
             "\"ch\":[%d,%d,%d],\"trip\":%s,\"pzem_ok\":%s,"
             "\"v\":%.1f,\"i\":%.3f,\"p\":%.1f,\"e\":%.0f,\"f\":%.1f,\"pf\":%.2f,"
             "\"i2c_count\":%u}",
             SMART_OUTLET_HW_REV,
             wifi_prov_get_ip().c_str(),
             wifi_prov_is_connected() ? WiFi.RSSI() : 0,
             s_mqtt.connected() ? "true" : "false",
             s_relay_state[0] ? 1 : 0,
             s_relay_state[1] ? 1 : 0,
             s_relay_state[2] ? 1 : 0,
             s_overcurrent_latched ? "true" : "false",
             s_reading.valid ? "true" : "false",
             s_reading.voltage_v, s_reading.current_a, s_reading.power_w,
             s_reading.energy_wh, s_reading.freq_hz, s_reading.pf,
             s_i2c_count);
    return String(buf);
}

// ============================================================================
// MQTT Helpers
// ============================================================================
static void publish_relay_status(uint8_t ch)
{
    if (!s_mqtt.connected() || ch >= RELAY_COUNT) return;
    const char *payload = s_relay_state[ch] ? "ON" : "OFF";
    s_mqtt.publish(TOPIC_CH_STATUS[ch], payload, /*retained=*/ true);
    if (ch == 0) {
        // Legacy v1 compatibility topic
        s_mqtt.publish(TOPIC_V1_STATUS, payload, /*retained=*/ true);
    }
}

static void publish_all_status()
{
    for (uint8_t i = 0; i < RELAY_COUNT; ++i) {
        publish_relay_status(i);
    }
}

static void publish_telemetry()
{
    if (!s_mqtt.connected()) return;
    String json = build_status_json();
    s_mqtt.publish(TOPIC_TELEMETRY, json.c_str(), /*retained=*/ false);
}

static void handle_channel_payload(uint8_t ch, const char *cmd)
{
    if (strcasecmp(cmd, "ON") == 0 || strcmp(cmd, "1") == 0) {
        relay_set(ch, true);
    } else if (strcasecmp(cmd, "OFF") == 0 || strcmp(cmd, "0") == 0) {
        relay_set(ch, false);
    } else if (strcasecmp(cmd, "TOGGLE") == 0) {
        relay_set(ch, !s_relay_state[ch]);
    }
}

static void mqtt_callback(char *topic, byte *payload, unsigned int length)
{
    char msg[32] = {0};
    if (length >= sizeof(msg)) length = sizeof(msg) - 1;
    memcpy(msg, payload, length);
    msg[length] = '\0';

    LOGF("[mqtt] RX [%s]: %s\n", topic, msg);

    if (strcmp(topic, TOPIC_V1_CMD) == 0) {
        if (strcasecmp(msg, "ALL_ON") == 0) relay_set_all(true);
        else if (strcasecmp(msg, "ALL_OFF") == 0) relay_set_all(false);
        else handle_channel_payload(0, msg);
        return;
    }

    if (strcmp(topic, TOPIC_ALL_CMD) == 0) {
        if (strcasecmp(msg, "ON") == 0) relay_set_all(true);
        else if (strcasecmp(msg, "OFF") == 0) relay_set_all(false);
        else if (strcasecmp(msg, "CLEAR_TRIP") == 0) {
            s_overcurrent_latched = false;
            LOGLN("[safety] Over-current latch cleared via MQTT.");
            publish_telemetry();
        }
        return;
    }

    for (uint8_t i = 0; i < RELAY_COUNT; ++i) {
        if (strcmp(topic, TOPIC_CH_CMD[i]) == 0) {
            handle_channel_payload(i, msg);
            return;
        }
    }
}

static void mqtt_connect()
{
    if (s_mqtt.connected()) return;
    const uint32_t now = millis();
    if (now - s_last_mqtt_attempt_ms < MQTT_RECONNECT_INTERVAL_MS) return;
    s_last_mqtt_attempt_ms = now;

    if (strlen(MQTT_HOST) == 0) return;

    LOGF("[mqtt] Connecting to %s:%d as %s ...\n", MQTT_HOST, MQTT_PORT, MQTT_CLIENT_ID);
    bool ok = (strlen(MQTT_USERNAME) > 0)
        ? s_mqtt.connect(MQTT_CLIENT_ID, MQTT_USERNAME, MQTT_PASSWORD)
        : s_mqtt.connect(MQTT_CLIENT_ID);

    if (ok) {
        LOGLN("[mqtt] Connected!");
        s_mqtt.subscribe(TOPIC_V1_CMD, 1);
        s_mqtt.subscribe(TOPIC_ALL_CMD, 1);
        for (uint8_t i = 0; i < RELAY_COUNT; ++i) {
            s_mqtt.subscribe(TOPIC_CH_CMD[i], 1);
        }
        s_mqtt.publish(TOPIC_PROV, "Started", /*retained=*/ true);
        publish_all_status();
        publish_telemetry();
    } else {
        LOGF("[mqtt] Failed rc=%d, retry in %lu ms\n", s_mqtt.state(), (unsigned long)MQTT_RECONNECT_INTERVAL_MS);
    }
}

// ============================================================================
// Local Web Dashboard (STA mode only — never conflicts with AP Captive Portal)
// ============================================================================
static void start_local_dashboard()
{
    if (s_dash_started || wifi_prov_is_ap_mode()) return;

    s_dash_server.on("/", HTTP_GET, []() {
        s_dash_server.send(200, "text/html", DASH_HTML);
    });

    s_dash_server.on("/api/status", HTTP_GET, []() {
        s_dash_server.send(200, "application/json", build_status_json());
    });

    s_dash_server.on("/api/relay", HTTP_POST, []() {
        String chArg = s_dash_server.arg("ch");
        String stArg = s_dash_server.arg("state");
        if (chArg == "all") {
            relay_set_all(stArg.equalsIgnoreCase("on"));
        } else {
            int ch = chArg.toInt();
            if (ch >= 1 && ch <= RELAY_COUNT) {
                handle_channel_payload(static_cast<uint8_t>(ch - 1), stArg.c_str());
            }
        }
        s_dash_server.send(200, "application/json", build_status_json());
    });

    s_dash_server.on("/api/clear_trip", HTTP_POST, []() {
        s_overcurrent_latched = false;
        LOGLN("[safety] Over-current latch cleared via Web Dashboard.");
        publish_telemetry();
        s_dash_server.send(200, "application/json", build_status_json());
    });

    s_dash_server.begin();
    s_dash_started = true;
    LOGF("[web] Local Dashboard active at http://%s/\n", WiFi.localIP().toString().c_str());
}

static void on_wifi_connected()
{
    LOGLN("[main] WiFi STA ready -> starting Local Dashboard & MQTT");
    start_local_dashboard();
    mqtt_connect();
}

static void on_wifi_disconnected()
{
    LOGLN("[main] WiFi STA lost -> MQTT paused until reconnect");
}

// ============================================================================
// BOOT Button (SW2 / GPIO0): Short press -> toggle CH1 | Hold 3s -> Reset WiFi
// ============================================================================
static void button_loop()
{
    const int level = digitalRead(PIN_BTN_BOOT);
    if (level == LOW) {
        if (!s_btn_pressed) {
            s_btn_pressed  = true;
            s_btn_press_ms = millis();
            LOGLN("[btn] SW2 pressed (short=toggle CH1, hold 3s=erase WiFi)...");
        } else if (millis() - s_btn_press_ms >= RESET_BTN_HOLD_MS) {
            LOGLN("[btn] 3s hold -> Turning ALL relays OFF & erasing WiFi credentials!");
            relay_set_all(false);
            wifi_prov_erase_credentials();
            delay(1500);
            ESP.restart();
        }
    } else if (s_btn_pressed) {
        const uint32_t held = millis() - s_btn_press_ms;
        s_btn_pressed = false;
        if (held >= 50 && held < 2000) {
            relay_set(0, !s_relay_state[0]);
        }
    }
}

// ============================================================================
// Interactive Serial Bring-Up CLI (115200 bps)
// ============================================================================
static void print_cli_status()
{
    Serial.println("\n--- SmartOutlet v2 Status ---");
    Serial.printf("WiFi  : %s (IP: %s, RSSI: %d dBm)\n",
                  wifi_prov_is_ap_mode() ? "AP_PORTAL" : (wifi_prov_is_connected() ? "CONNECTED" : "CONNECTING"),
                  wifi_prov_get_ip().c_str(),
                  wifi_prov_is_connected() ? WiFi.RSSI() : 0);
    Serial.printf("MQTT  : %s (%s:%d)\n", s_mqtt.connected() ? "CONNECTED" : "DISCONNECTED", MQTT_HOST, MQTT_PORT);
    Serial.printf("Relays: CH1=%s | CH2=%s | CH3=%s | Trip=%s\n",
                  s_relay_state[0] ? "ON" : "OFF",
                  s_relay_state[1] ? "ON" : "OFF",
                  s_relay_state[2] ? "ON" : "OFF",
                  s_overcurrent_latched ? "LATCHED" : "OK");
    if (s_reading.valid) {
        Serial.printf("PZEM  : %.1f V | %.3f A | %.1f W | %.0f Wh | %.1f Hz | PF %.2f\n",
                      s_reading.voltage_v, s_reading.current_a, s_reading.power_w,
                      s_reading.energy_wh, s_reading.freq_hz, s_reading.pf);
    } else {
        Serial.println("PZEM  : No reply (check CN1B wiring & AC mains)");
    }
    Serial.printf("Memory: FreeHeap=%lu B | FreePSRAM=%lu B | I2C=%u dev\n",
                  (unsigned long)ESP.getFreeHeap(), (unsigned long)ESP.getFreePsram(), s_i2c_count);
}

static void handle_serial_cmd(String cmd)
{
    cmd.trim();
    cmd.toLowerCase();
    if (cmd == "1") relay_set(0, !s_relay_state[0]);
    else if (cmd == "2") relay_set(1, !s_relay_state[1]);
    else if (cmd == "3") relay_set(2, !s_relay_state[2]);
    else if (cmd == "on") relay_set_all(true);
    else if (cmd == "off") relay_set_all(false);
    else if (cmd == "clear") {
        s_overcurrent_latched = false;
        Serial.println("[safety] Over-current latch cleared.");
    } else if (cmd == "i2c") {
        scan_i2c_bus();
    } else if (cmd == "pzem") {
        s_reading = s_pzem.readAll();
        print_cli_status();
    } else if (cmd == "resetwifi") {
        relay_set_all(false);
        wifi_prov_erase_credentials();
        delay(1000);
        ESP.restart();
    } else if (cmd == "status") {
        print_cli_status();
    } else {
        Serial.println("CLI: 1 | 2 | 3 | on | off | pzem | i2c | status | clear | resetwifi");
    }
}

// ============================================================================
// Setup & Loop
// ============================================================================
void setup()
{
    // 1. SAFETY FIRST: Force ALL 3 relays OFF immediately before WiFi/Serial init
    for (uint8_t i = 0; i < RELAY_COUNT; ++i) {
        digitalWrite(RELAY_PINS[i], RELAY_INACTIVE_LEVEL);
        pinMode(RELAY_PINS[i], OUTPUT);
        s_relay_state[i] = false;
    }
    pinMode(PIN_BTN_BOOT, INPUT_PULLUP);

    Serial.begin(115200);
    delay(250);
    LOGLN("\n==================================================");
    LOGF(" Smart Power Outlet %s (ESP32-S3-WROOM-1-N16R8)\n", SMART_OUTLET_HW_REV);
    LOGLN(" Safety Boot: ALL 3 Relays OFF | OC Trip >= 10.5 A");
    LOGLN("==================================================");

    // 2. Init I2C expansion bus (J_I2C) & PZEM-004T UART1 (CN1B)
    Wire.begin(PIN_I2C_SDA, PIN_I2C_SCL, I2C_FREQ_HZ);
    scan_i2c_bus();
    s_pzem.begin(PZEM_BAUD);

    // 3. Configure MQTT client (larger 512B buffer for JSON telemetry)
    s_mqtt.setServer(MQTT_HOST, MQTT_PORT);
    s_mqtt.setCallback(mqtt_callback);
    s_mqtt.setKeepAlive(60);
    s_mqtt.setBufferSize(512);

    // 4. Start non-blocking WiFi Provisioning (STA -> 15s failover -> AP Portal)
    wifi_prov_start(on_wifi_connected, on_wifi_disconnected);

    print_cli_status();
    Serial.println("Type 'help' for serial commands.");
}

void loop()
{
    // 1. WiFi Provisioning / STA monitor
    wifi_prov_loop();

    // 2. Local Web Dashboard (STA mode) & MQTT
    if (wifi_prov_is_connected()) {
        if (s_dash_started) {
            s_dash_server.handleClient();
        }
        if (!s_mqtt.connected()) {
            mqtt_connect();
        }
        s_mqtt.loop();
    }

    // 3. Physical BOOT button (short toggle CH1 / 3s WiFi reset)
    button_loop();

    // 4. Serial Bring-Up CLI
    if (Serial.available()) {
        String line = Serial.readStringUntil('\n');
        if (line.length() > 0) handle_serial_cmd(line);
    }

    // 5. Periodic PZEM-004T polling (1 Hz) + Over-Current Protection (>= 10.5 A for 1s)
    const uint32_t now = millis();
    if (now - s_last_pzem_poll_ms >= PZEM_POLL_INTERVAL_MS) {
        s_last_pzem_poll_ms = now;
        s_reading = s_pzem.readAll(150);

        if (s_reading.valid && s_reading.current_a >= OVERCURRENT_TRIP_A) {
            if (s_overcurrent_start_ms == 0) {
                s_overcurrent_start_ms = now;
            } else if (!s_overcurrent_latched && (now - s_overcurrent_start_ms >= OVERCURRENT_MS)) {
                trigger_overcurrent_trip(s_reading.current_a);
            }
        } else {
            s_overcurrent_start_ms = 0;
        }
    }

    // 6. Periodic MQTT Telemetry JSON (every 5s)
    if (wifi_prov_is_connected() && s_mqtt.connected() && (now - s_last_telemetry_ms >= TELEMETRY_INTERVAL_MS)) {
        s_last_telemetry_ms = now;
        publish_telemetry();
    }

    delay(5);
}
