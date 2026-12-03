// Header files declare shared types and functions; their implementations are
// in gps.cpp. #pragma once prevents a duplicate definition if included twice.
#pragma once
#include <Arduino.h>

// Named choices for the link state. :: selects a choice, for example
// GpsStatus::WaitingForFix. This enum class is not an empty object class.
// NoData: no recent input. CheckingLink: bytes but no usable recent NMEA link.
// WaitingForFix: NMEA link works, but fresh location/speed are missing.
// Fix: a recent usable speed is available. These are our application statuses.
enum class GpsStatus { NoData, CheckingLink, WaitingForFix, Fix };
// One self-contained report for the screen. Default member values mean that
// GpsReading reading; starts with "no usable GPS", not a claimed 0-knot fix.
struct GpsReading {
  GpsStatus status = GpsStatus::NoData;
  // A valid zero speed is allowed; this flag distinguishes it from no speed.
  bool speedValid = false;
  float knots = 0.0f;
};

// Function declarations let main.cpp call these jobs without knowing the
// parser's internals. beginGps configures input; serviceGps consumes queued
// bytes; getGpsReading returns the current freshness-checked report.
void beginGps();
void serviceGps();
GpsReading getGpsReading(unsigned long now);
