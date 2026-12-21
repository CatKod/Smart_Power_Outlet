#pragma once
/**
 * @file pzem004t_v3.h
 * @brief Lightweight, zero-dependency Modbus-RTU driver for Peacefair PZEM-004T v3.0.
 *
 * Reads all 10 input registers (0x0000..0x0009) in a single transaction with CRC-16 check.
 */

#include <Arduino.h>

struct PzemReading {
    bool  valid     = false;
    float voltage_v = 0.0f;
    float current_a = 0.0f;
    float power_w   = 0.0f;
    float energy_wh = 0.0f;
    float freq_hz   = 0.0f;
    float pf        = 0.0f;
    uint16_t alarm  = 0;
};

class Pzem004tV3 {
public:
    Pzem004tV3(HardwareSerial& serial, uint8_t rxPin, uint8_t txPin, uint8_t addr = 0xF8)
        : _ser(serial), _rx(rxPin), _tx(txPin), _addr(addr) {}

    void begin(uint32_t baud = 9600) {
        _ser.begin(baud, SERIAL_8N1, _rx, _tx);
    }

    PzemReading readAll(uint32_t timeoutMs = 200) {
        PzemReading r;
        // Flush stale bytes
        while (_ser.available()) { _ser.read(); }

        // Modbus Function 0x04: Read 10 Input Registers starting at 0x0000
        uint8_t req[8] = { _addr, 0x04, 0x00, 0x00, 0x00, 0x0A, 0x00, 0x00 };
        uint16_t crc = crc16(req, 6);
        req[6] = static_cast<uint8_t>(crc & 0xFF);
        req[7] = static_cast<uint8_t>((crc >> 8) & 0xFF);
        _ser.write(req, sizeof(req));
        _ser.flush();

        // Expected reply: [addr][0x04][20][20 bytes data][crcL][crcH] = 25 bytes
        uint8_t buf[25] = {0};
        size_t got = 0;
        const uint32_t t0 = millis();
        while (got < sizeof(buf) && (millis() - t0) < timeoutMs) {
            if (_ser.available()) {
                buf[got++] = static_cast<uint8_t>(_ser.read());
            } else {
                delay(1);
            }
        }
        if (got != sizeof(buf) || buf[1] != 0x04 || buf[2] != 20) {
            return r;
        }
        const uint16_t rxCrc = static_cast<uint16_t>(buf[23]) | (static_cast<uint16_t>(buf[24]) << 8);
        if (rxCrc != crc16(buf, 23)) {
            return r;
        }

        auto u16 = [&](size_t idx) -> uint16_t {
            return (static_cast<uint16_t>(buf[idx]) << 8) | buf[idx + 1];
        };
        auto u32_pzem = [&](size_t idx) -> uint32_t {
            // PZEM-004T v3 stores 32-bit values as [low-word, high-word]
            uint32_t lo = u16(idx);
            uint32_t hi = u16(idx + 2);
            return (hi << 16) | lo;
        };

        r.voltage_v = u16(3) * 0.1f;
        r.current_a = u32_pzem(5) * 0.001f;
        r.power_w   = u32_pzem(9) * 0.1f;
        r.energy_wh = static_cast<float>(u32_pzem(13));
        r.freq_hz   = u16(17) * 0.1f;
        r.pf        = u16(19) * 0.01f;
        r.alarm     = u16(21);
        r.valid     = true;
        return r;
    }

private:
    static uint16_t crc16(const uint8_t* data, size_t len) {
        uint16_t crc = 0xFFFF;
        for (size_t i = 0; i < len; ++i) {
            crc ^= data[i];
            for (int b = 0; b < 8; ++b) {
                crc = (crc & 1) ? ((crc >> 1) ^ 0xA001) : (crc >> 1);
            }
        }
        return crc;
    }

    HardwareSerial& _ser;
    uint8_t _rx;
    uint8_t _tx;
    uint8_t _addr;
};
