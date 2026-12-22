#pragma once
/**
 * @file board_pins_v2.h
 * @brief Copper-verified GPIO Pin Map for SmartOutlet_v2 (ESP32-S3-WROOM-1-N16R8).
 *
 * Auto-verified 1:1 against live EasyEDA Pro PCB1 (Gate 8 final, DRC = 0):
 *   - 3x Isolated Relay Channels (PC817 + S8050 + Omron G5LE-14 5VDC)
 *   - 1x PZEM-004T v3.0 UART (BSS138 3.3V <-> 5V level shifter -> CN1B)
 *   - 1x I2C Expansion Header J_I2C (4-pin 2.54mm with on-board 4.7k pull-ups)
 *   - 1x 3-Row GPIO Expansion Header J_EXP (16x safe GPIOs + GND + 3V3)
 *   - Strapping pins (GPIO3, 45, 46) & OPI PSRAM pins (GPIO35, 36, 37) kept NC.
 */

#include <Arduino.h>

namespace BoardV2 {

// ============================================================================
// 1. 3-Channel Relay Control (Active HIGH -> PC817 -> S8050 -> K1/K2/K3)
//    Hardware 10k pull-downs (R_PD1..3) keep relays OFF during reset/boot.
//    Hardware LEDs (LED_R1..3) are directly driven by each relay coil circuit.
// ============================================================================
constexpr uint8_t PIN_RELAY_1 = 4;   // U1.4  -> RELAY1_CTRL -> U2 (PC817) -> K1 (J2)
constexpr uint8_t PIN_RELAY_2 = 5;   // U1.5  -> RELAY2_CTRL -> U4 (PC817) -> K2 (J3)
constexpr uint8_t PIN_RELAY_3 = 6;   // U1.6  -> RELAY3_CTRL -> U5 (PC817) -> K3 (J4)

constexpr uint8_t RELAY_COUNT = 3;
constexpr uint8_t RELAY_PINS[RELAY_COUNT] = { PIN_RELAY_1, PIN_RELAY_2, PIN_RELAY_3 };
constexpr uint8_t RELAY_ACTIVE_LEVEL   = HIGH;
constexpr uint8_t RELAY_INACTIVE_LEVEL = LOW;

// ============================================================================
// 2. PZEM-004T v3.0 Energy Meter UART (UART1, 9600 bps, 8N1)
//    3.3V <-> 5V bidirectional BSS138 level shifter (Q_LV1, Q_LV2) -> CN1B
// ============================================================================
constexpr uint8_t PIN_PZEM_TX = 17;  // U1.10 -> PZEM_UART_TX -> Q_LV1 -> CN1B.4 (PZEM RX)
constexpr uint8_t PIN_PZEM_RX = 18;  // U1.11 -> PZEM_UART_RX <- Q_LV2 <- CN1B.3 (PZEM TX)
constexpr uint32_t PZEM_BAUD  = 9600;
constexpr uint8_t  PZEM_ADDR  = 0xF8; // Broadcast / default PZEM-004T v3.0 address

// ============================================================================
// 3. I2C Expansion Header J_I2C (Pin1=3V3, Pin2=GND, Pin3=SDA, Pin4=SCL)
//    On-board 4.7k 1206 pull-up resistors (R_SDA, R_SCL) to +3V3.
// ============================================================================
constexpr uint8_t PIN_I2C_SDA = 8;   // U1.12 -> I2C_SDA -> J_I2C.3
constexpr uint8_t PIN_I2C_SCL = 9;   // U1.17 -> I2C_SCL -> J_I2C.4
constexpr uint32_t I2C_FREQ_HZ = 100000;

// ============================================================================
// 4. Console UART0 (CH340C USB-C + J9 4-pin debug header) & Buttons
// ============================================================================
constexpr uint8_t PIN_UART0_TX = 43; // U1.37 -> UART0_TX -> U9 (CH340C) / J9.2
constexpr uint8_t PIN_UART0_RX = 44; // U1.36 -> UART0_RX -> U9 (CH340C) / J9.3
constexpr uint8_t PIN_BTN_BOOT = 0;  // U1.27 -> ESP_IO0  -> SW2 (Active LOW, 10k pull-up R14)
// Note: SW1 (RST) drives hardware EN (U1.3) with 10k/1uF RC reset delay (1.08 ms verified).

// ============================================================================
// 5. 16-Pin Unused GPIO Expansion Header (J_EXP_SIG / J_EXP_GND / J_EXP_3V3)
//    Index 0..15 corresponds directly to J_EXP_SIG Pin 1..16 (2.54 mm pitch).
// ============================================================================
constexpr uint8_t EXP_GPIO_COUNT = 16;
constexpr uint8_t EXP_GPIOS[EXP_GPIO_COUNT] = {
    1,  2,  7,  10, 11, 12, 13, 14,   // J_EXP_SIG Pins 1..8
    15, 16, 21, 38, 39, 40, 41, 42    // J_EXP_SIG Pins 9..16
};

// ============================================================================
// 6. Electrical Protection Limits (Matched to 2oz PCB + 10A Fuse + G5LE-14)
// ============================================================================
constexpr float MAX_TOTAL_CURRENT_A  = 10.0f;  // Hardware limit: 10A/250V fuse F1 & G5LE-14
constexpr float OVERCURRENT_TRIP_A   = 10.5f;  // Software fast-trip threshold
constexpr uint32_t OVERCURRENT_MS    = 1000;   // Sustained duration before emergency trip

} // namespace BoardV2
