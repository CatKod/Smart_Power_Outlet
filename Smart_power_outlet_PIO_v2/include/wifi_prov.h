#pragma once
/**
 * @file wifi_prov.h
 * @brief WiFi Provisioning & Captive Portal for SmartOutlet_v2 (ESP32-S3).
 *
 * Ported from Smart_power_outlet_PIO v1:
 *   1. Loads SSID/password from ESP32 NVS (Preferences, namespace "wifi").
 *   2. Attempts STA connection; on 15s timeout, switches to AP Captive Portal.
 *   3. AP SSID "O_Dien_Thong_Minh" with DNS redirect + Web UI at 192.168.4.1.
 *   4. Saves credentials to NVS and restarts on form submission.
 */

#include <Arduino.h>
#include <functional>

#define WIFI_FAILOVER_TIMEOUT_MS 15000
#define WIFI_PROV_AP_SSID        "O_Dien_Thong_Minh"
#define WIFI_PROV_NAMESPACE      "wifi"

typedef std::function<void()> wifi_connected_cb_t;
typedef std::function<void()> wifi_disconnected_cb_t;

void wifi_prov_start(wifi_connected_cb_t connected_cb,
                     wifi_disconnected_cb_t disconnected_cb);
void wifi_prov_loop();
void wifi_prov_erase_credentials();
bool wifi_prov_is_connected();
bool wifi_prov_is_ap_mode();
String wifi_prov_get_ip();
