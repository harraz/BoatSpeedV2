#pragma once
#include <Arduino.h>
#include "gps.h"

// Data passed to the screen; drawing does not alter sailing calculations.
enum class DisplayMode {
  SelectTack, SetReference, CompassLost, OnReference, Pending, Lifted, Headed
};

struct DisplayState {
  const char *tackName = "SELECT TACK";
  DisplayMode mode = DisplayMode::CompassLost;
  bool headingValid = false;
  bool referenceSaved = false;
  float heading = 0.0f;
  float reference = 0.0f;
  float change = 0.0f; // Positive = lifted, independent of tack.
  float neutralDegrees = 5.0f;
  GpsReading gps;
  bool showNgz = false;
  bool windEstimateValid = false;
  bool windReferenceStarboard = false;
  float windFrom = 0.0f; // Magnetic bearing FROM which the wind is estimated.
  float closeHauledAngle = 40.0f; // Assumption, not a wind measurement.

};

bool beginDisplay();
void serviceDisplay(const DisplayState &state);
