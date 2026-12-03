// Shared screen interface. A header describes types/functions used by more
// than one .cpp file; #pragma once avoids repeated definitions in one build unit.
#pragma once
#include <Arduino.h>
#include "gps.h"

// Data passed to the screen; drawing does not alter sailing calculations.
// These are named display situations, not the contents of the screen itself.
// OnReference keeps its internal name, but is shown to the sailor as STEADY.
enum class DisplayMode {
  SelectTack, SetReference, CompassLost, OnReference, Pending, Lifted, Headed
};

// struct groups the values needed for a screen update into one record.
// Defaults after = are used when main.cpp creates DisplayState screen;.
// float keeps fractional readings; bool holds a yes/no fact. Zero is a real
// angle/speed, so validity flags must be checked separately from numeric values.
struct DisplayState {
  // const char * points to fixed text; this record does not own a new text
  // allocation. The label remains available while the renderer uses it.
  const char *tackName = "SELECT TACK";
  DisplayMode mode = DisplayMode::CompassLost;
  bool headingValid = false;
  bool referenceSaved = false;
  float heading = 0.0f;
  float reference = 0.0f;
  // This sign has already been adjusted by tack in main.cpp.
  float change = 0.0f; // Positive = lifted, independent of tack.
  float neutralDegrees = 5.0f;
  // A nested record: GPS status, speed validity, and speed in knots.
  GpsReading gps;
  // View choice is separate from the sailing mode above (e.g. HEADED).
  bool showNgz = false;
  bool windEstimateValid = false;
  // Which tack supplied the last wind estimate: controls the solid/dashed edge.
  bool windReferenceStarboard = false;
  // This is a saved estimate, not a continuously measured wind direction.
  float windFrom = 0.0f; // Magnetic bearing FROM which the wind is estimated.
  float closeHauledAngle = 40.0f; // Assumption, not a wind measurement.

};

// Public entry points: initialize once, then service repeatedly from loop().
// const DisplayState & means read the caller's record without copying it or
// modifying it; & here is a reference parameter, not an address calculation.
bool beginDisplay();
void serviceDisplay(const DisplayState &state);
