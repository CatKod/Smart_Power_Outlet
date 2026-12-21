#pragma once
/**
 * @file debug_log.h
 * @brief Toggleable serial debug logging (ported from Smart_power_outlet_PIO v1).
 */

#include <Arduino.h>

#ifndef DEBUG_MODE
#define DEBUG_MODE 1
#endif

#if DEBUG_MODE
  #define LOGLN(x)       Serial.println(x)
  #define LOGF(fmt, ...) Serial.printf((fmt), ##__VA_ARGS__)
#else
  #define LOGLN(x)       ((void)0)
  #define LOGF(fmt, ...) ((void)0)
#endif
