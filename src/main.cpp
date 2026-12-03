// BoatSpeed v2 uses C++, the language used by the Arduino framework.
// Read setup() for startup, then loop() for the repeating work; the other
// functions are named jobs those two functions call.
// #include imports declarations so the compiler knows the library functions:
// Arduino = pins/timers/USB Serial; Wire = the compass's I2C bus;
// display.h = our screen/GPS data types; math.h = angle and remainder functions.
#include <Arduino.h>
#include <Wire.h>
#include "display.h"
#include <math.h>

// constexpr makes a value a compile-time constant: it cannot change while running.
// uint8_t is an unsigned 8-bit integer (0..255), suitable for an I2C address.
// 0x means hexadecimal: 0x0E is decimal 14, the chip address, not a GPIO pin.
constexpr uint8_t ADDRESS = 0x0E;
bool ready = false;  // check that the compass is responding

// Inclusive neutral band: -5 through +5 degrees.
// float keeps fractional numbers; the f in 5.0f selects that numeric type.
// The k prefix is only our naming convention for constants, not C++ syntax.
// unsigned long matches millis(), Arduino's millisecond timer. 2000 ms = 2 s.
constexpr float kNeutralDegrees = 5.0f;
constexpr unsigned long kShiftPersistenceMs = 2000;
constexpr unsigned long kViewHoldMs = 1000;
constexpr float kCloseHauledAngleDegrees = 40.0f;
// bool stores true/false. These variables live outside any function, so they
// keep their values between loop() calls. They are in RAM, not permanent storage:
// a reset/power-off restores these initial values. The wind estimate is global
// even though each tack has its own separate heading reference below.
bool showNgz = false;
bool windEstimateAvailable = false;
bool windReferenceStarboard = false;
float estimatedWindFrom = 0.0f;

// A function receives an input in parentheses and returns a result of the type
// before its name. Here: accept a fractional angle and return an angle in 0..360.
// fmodf gives the remainder after full turns: 390 -> 30, -10 -> -10.
// The ?: expression means "if the condition is true, use the first value;
// otherwise use the second": adding 360 changes -10 into 350.
float normalizeHeading(float heading) {
  heading = fmodf(heading, 360.0f);
  return heading < 0.0f ? heading + 360.0f : heading;
}

// An enum class is a list of named choices, not a class with empty objects.
// :: selects a name from that list, e.g. ShiftStatus::Lifted.
// requested = what this one reading suggests; candidateShift = the direction
// being timed; shiftStatus = the result currently reported to the user.
enum class ShiftStatus {
  OnReference,
  Pending,
  Lifted,
  Headed
};

// Store one classification so Serial and the screen report the same result.
ShiftStatus shiftStatus = ShiftStatus::OnReference;
ShiftStatus candidateShift = ShiftStatus::OnReference;
unsigned long candidateSince = 0;

// void means this function does its work without returning a result.
// Discard any partly completed two-second wait; keep the saved tack headings.
void resetShiftTracking() {
  shiftStatus = ShiftStatus::OnReference;
  candidateShift = ShiftStatus::OnReference;
  candidateSince = 0;
}

// change has already been adjusted for the selected tack: positive = lift.
// A reading must remain outside the neutral band in the same direction for
// two seconds. This is a persistence check, not an average of readings.
void updateShiftStatus(float change, unsigned long now) {
  ShiftStatus requested = ShiftStatus::OnReference;
  if (change > kNeutralDegrees) requested = ShiftStatus::Lifted;
  else if (change < -kNeutralDegrees) requested = ShiftStatus::Headed;

  // Returning inside the neutral band immediately cancels a pending shift.
  if (requested == ShiftStatus::OnReference) {
    resetShiftTracking();
    return;
  }

  // A new direction must persist from its first qualifying measurement.
  if (requested != candidateShift) {
    candidateShift = requested;
    candidateSince = now;
  }

  // Subtracting unsigned timer values measures elapsed time, including across
  // millis() wrapping back to zero, provided we use these short intervals.
  // >= means "at least"; ?: chooses a confirmed direction or Pending.
  shiftStatus = now - candidateSince >= kShiftPersistenceMs
                    ? requested : ShiftStatus::Pending;
}


// The value and its validity are separate. A zero-degree heading is a real
// heading; headingAvailable tells us whether the measurement can be used.
// The timestamp lets us reject an old value rather than present it as live.
float currentHeading = 0.0f;
bool headingAvailable = false;
unsigned long headingUpdatedAt = 0;

// struct groups related values into one record. Each tack needs its own record.
// const char * points to fixed text (the tack name); it is not a writable text
// array. saved distinguishes a genuine saved heading of 0 from "not saved".
struct TackReference {
  float heading;       // Saved reference in degrees
  const char *name;    // Label for printed messages
  bool saved;          // Has a reference been captured?
};

// Braces initialize the members in declaration order: heading, name, saved.
// Creating the record does not capture the compass: the Ref action does that.
TackReference portTack{0.0f, "Port", false};
TackReference starboardTack{0.0f, "Starboard", false};

// Selecting a tack does not change either saved reference.
// A pointer stores the location of a record rather than another copied record.
// * in this declaration says "pointer to TackReference". nullptr means it
// points to no record yet. Later &portTack gets the Port record's location;
// activeTack->heading accesses the heading inside whichever record it selects.
TackReference *activeTack = nullptr;

// Each physical button has one explicit job.
enum class ButtonAction {
  SelectPort,
  SelectStarboard,
  SaveReference,
  ToggleView
};

// Accept a change only after it remains steady for 25 ms.
// This filters the rapid electrical changes caused by switch contact bounce.
// Each Button record remembers both the electrical signal and the accepted
// state: lastReading is the most recent raw level; stableReading is the
// debounced level the program has accepted. HIGH/LOW are Arduino names for electrical logic levels, not tack names.
// changedAt times contact bounce; pressedAt times the Ref hold. A true
// longPressHandled prevents repeated view changes during one continuous hold.
// Members with = values get those defaults when we create a Button below.
struct Button {
  uint8_t pin;
  ButtonAction action; // The job this physical switch performs.
  bool lastReading = HIGH;
  bool stableReading = HIGH;
  unsigned long changedAt = 0;
  unsigned long pressedAt = 0;
  bool longPressHandled = false;
};

// Pin labels are translated by the D1 mini board definitions: D3 is GPIO0,
// not GPIO3. A0 is the analog input; its Port-button resistor divider requires
// analogRead(), which is why checkButton() treats that pin specially.
Button portButton{A0, ButtonAction::SelectPort};
Button starboardButton{D0, ButtonAction::SelectStarboard};
Button referenceButton{D3, ButtonAction::SaveReference};

// Decide what a confirmed press does; keep this separate from debounce.
// switch chooses one action from the enum. break leaves the switch and lets
// the rest of this function run; return leaves the whole function immediately.
// == compares values; = assigns a new value. ! means "not" (true becomes false).
void handleButtonPress(ButtonAction action) {
  switch (action) {
    case ButtonAction::ToggleView:
      showNgz = !showNgz;
      Serial.println(showNgz ? "View: estimated NGZ" : "View: large shift number");
      return; // Changing views never saves or resets a reference.

    case ButtonAction::SelectPort:
      activeTack = &portTack;
      resetShiftTracking();
      break;

    case ButtonAction::SelectStarboard:
      activeTack = &starboardTack;
      resetShiftTracking();
      break;

    case ButtonAction::SaveReference:
      // Ref cannot write through a pointer until a tack record is selected.
      // These early returns leave any previously saved reference untouched.
      if (activeTack == nullptr) {
        Serial.println("Reference not saved: select Port or Starboard first.");
        return;
      }
      // || means OR: refuse the save if the sample is missing OR too old.
      // millis() is called now, so a previously valid but stale heading is rejected.
      if (!headingAvailable || millis() - headingUpdatedAt >= 1000) {
        Serial.println("Reference not saved: no recent compass reading.");
        return;
      }

      // Only the reference button writes a tack's saved heading.
      // -> writes directly into the selected Port/Starboard record. This is
      // why selecting another tack later can restore its own saved heading.
      activeTack->heading = currentHeading;
      activeTack->saved = true;
      // A Ref tap asserts that the boat is settled close-hauled.
      // On starboard, the wind is to the right of the bow; reverse on port.
      windReferenceStarboard = activeTack == &starboardTack;
      estimatedWindFrom = normalizeHeading(currentHeading +
          (windReferenceStarboard ? kCloseHauledAngleDegrees : -kCloseHauledAngleDegrees));
      windEstimateAvailable = true;
      resetShiftTracking();
      // printf inserts values into a format string: %s = text, %.1f = a number
      // with one decimal place; \n ends the printed line in the serial monitor.
      Serial.printf("%s reference saved: %.1f degrees\n",
                    activeTack->name, activeTack->heading);
      return;
  }

  // Selection feedback; keep any previously saved reference for this tack.
  Serial.printf("%s selected\n", activeTack->name);
  if (!activeTack->saved) {
    Serial.println("SET REFERENCE: settle close-hauled, then press Reference.");
  }
}

// & in a function parameter means "reference": work on the original Button,
// not a temporary copy. Its remembered states/times must survive this call.
// This differs from &portTack above, where & obtains a variable's address.
void checkButton(Button &button) {
  const unsigned long now = millis();
  bool reading;
  if (button.pin == A0) {
    // A0: 10k to GND; button connects to 3.3V through another 10k.
    // Released is near 0; pressed is around half-scale. Separate thresholds
    // prevent small voltage changes from repeatedly changing the state.
    // static inside a function initializes this variable once, then keeps it
    // for later calls. A normal local variable would be recreated each call.
    // This one timer is sufficient because only the Port button uses A0.
    static unsigned long lastAnalogAt = 0;
    if (now - lastAnalogAt < 5) return;
    lastAnalogAt = now;
    // analogRead returns a number (nominally 0..1023), not HIGH/LOW. The
    // divider gives about half-scale when pressed and near zero when released.
    // We turn those analog readings into the same LOW=pressed convention as
    // the other buttons. In the middle band we keep the previous reading:
    // that gap between thresholds prevents chatter from small voltage changes.
    const int value = analogRead(A0);
    reading = button.lastReading;
    if (value >= 350) reading = LOW;  // Pressed.
    else if (value <= 150) reading = HIGH; // Released.
  } else {
    reading = digitalRead(button.pin);
  }

  // != means "different". Every raw transition restarts the 25ms timer.
  // We do not accept the new state until it stays unchanged for that interval.
  if (reading != button.lastReading) {
    button.lastReading = reading;
    button.changedAt = now;
  }

  // && means AND: both conditions must be true before accepting the change.
  // Tack buttons act on press. Ref waits for release so we can first determine
  // whether this is a short save or a long view-switch hold.
  if (reading != button.stableReading && now - button.changedAt >= 25) {
    button.stableReading = reading;
    if (reading == LOW) {
      button.pressedAt = now;
      button.longPressHandled = false;
      if (button.action != ButtonAction::SaveReference) handleButtonPress(button.action);
    } else if (button.action == ButtonAction::SaveReference) {
      // Delay a Ref save until release, so a view-switch hold cannot save.
      if (!button.longPressHandled && now - button.pressedAt < kViewHoldMs) {
        handleButtonPress(ButtonAction::SaveReference);
      } else if (!button.longPressHandled) {
        handleButtonPress(ButtonAction::ToggleView);
        button.longPressHandled = true;
      }
    }
  }
  // Check the hold even without another signal transition. Otherwise keeping
  // Ref down would never generate another event to trigger the view switch.
  if (button.action == ButtonAction::SaveReference && button.stableReading == LOW &&
      !button.longPressHandled && now - button.pressedAt >= kViewHoldMs) {
    handleButtonPress(ButtonAction::ToggleView);
    button.longPressHandled = true;
  }
}

// All three switches use the same function, with their own remembered state.
// Calling this frequently makes presses responsive without hardware interrupts.
void checkButtons() {
  checkButton(portButton);
  checkButton(starboardButton);
  checkButton(referenceButton);
}

// A register is a numbered one-byte control/data location inside the sensor.
// This helper returns true for a successful I2C write, false for a bus error.
// beginTransmission selects the chip; write queues bytes in RAM. Only
// endTransmission sends them over SDA (data), timed by SCL (clock).
bool writeRegister(uint8_t reg, uint8_t value) {
  Wire.beginTransmission(ADDRESS);
  Wire.write(reg);
  Wire.write(value);

  uint8_t error = Wire.endTransmission();
  // Serial.printf("Write register 0x%02X: result %u\n", reg, error);

  return error == 0;
}

// data is a pointer to caller-provided byte storage. count says how many
// bytes to receive. First write the starting register number, then read from it.
// false in endTransmission(false) avoids STOP so requestFrom can use a repeated
// START. Check the received length before accessing any measurement bytes.
bool readRegisters(uint8_t reg, uint8_t *data, uint8_t count) {
  Wire.beginTransmission(ADDRESS);
  Wire.write(reg);

  if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom(ADDRESS, count) != count) return false;

  // i is an array index, starting at zero. i++ adds one after each pass.
  // Wire.read() removes a byte already received into the library's buffer;
  // it does not start another full I2C exchange for each array element.
  for (uint8_t i = 0; i < count; i++) {
    data[i] = Wire.read();
  }
  return true;
}

// The IST8310 splits each signed 16-bit reading into low and high bytes.
// uint16_t holds all combined bit patterns; int16_t represents -32768..32767.
// << 8 shifts the high byte eight bit positions; | joins it with the low byte.
// Negative values use two's complement: e.g. 65465 - 65536 gives -71.
// int32_t makes that subtraction safe before storing the final signed result.
int16_t signedValue(uint8_t low, uint8_t high) {
  uint16_t value = uint16_t(low) | (uint16_t(high) << 8);
  return value < 32768 ? int16_t(value)
                       : int16_t(int32_t(value) - 65536);
}

// Arduino calls setup() once after reset. It configures hardware; loop() below
// is called repeatedly afterward. A return from setup() does not stop loop().
void setup() {
  // Initialize buttons even if compass initialization later fails.
  // Port button uses analog input A0 and its external resistor divider.
  pinMode(D0, INPUT);        // Starboard: external 10 kohm pull-up to 3.3 V.
  pinMode(D3, INPUT_PULLUP); // Reference: button to GND; release during power-on/reset.
  // Serial is the USB diagnostic connection. 115200 is its bits-per-second
  // setting; it is separate from the GPS's automatically detected serial rate.
  Serial.begin(115200);
  Serial.println("Ref: tap/release to save; hold 1 second to change view without saving.");
  delay(2000);

  beginDisplay();
  // Start GPS after TFT: SPI initialization also configures D6/MISO.
  // The TFT is write-only; D6 is now the GPS receive input.
  beginGps();

  // I2C needs two signals: SDA carries shared data; SCL supplies bit timing.
  // The compass's own device address is still needed even though it is the
  // only target on these wires. The TFT uses a separate SPI connection.
  Wire.begin(D2, D1); // SDA, SCL
  Wire.setClock(10000); // Slower speed for diagnosis

  // First check whether the address responds.
  Wire.beginTransmission(ADDRESS);
  uint8_t result = Wire.endTransmission();
  // Serial.printf("Address 0x%02X: result %u\n", ADDRESS, result);

  if (result != 0) {
    Serial.println("Address check failed.");
    return;
  }

  // An address acknowledgment only proves that something answered. Read the
  // identification register next to check that it matches the expected chip.
  // A startup failure leaves ready=false; correct wiring and reset to retry.
  // Read identification without issuing a reset.
  uint8_t id;
  if (!readRegisters(0x00, &id, 1)) {
    Serial.println("Chip ID read failed.");
    return;
  }

  // Serial.printf("Chip ID: 0x%02X (expected 0x10)\n", id);

  if (id != 0x10) {
    Serial.println("Unexpected chip ID.");
    return;
  }

  ready = true;
  // Serial.println("IST8310 identified.");


}

// const ... & is a read-only reference: inspect the saved record without
// copying it or modifying it. Choose the shorter turn across north:
// current 1 and saved 359 gives +2, not -358. Inputs are in 0..360.
float headingDifference(float current, const TackReference &reference) {
  float difference = current - reference.heading;

  if (difference > 180.0f) {
    difference -= 360.0f;
  } else if (difference < -180.0f) {
    difference += 360.0f;
  }

  return difference;
}

// Compass work is split into short steps rather than waiting in a while loop.
// millis() lets us ask "is it time yet?" without pausing button checks.
void updateCompass() {
  // These static variables remember progress between calls. The measurement
  // has two phases: request it, then check readiness later. Returning lets
  // buttons/GPS/display run while the sensor is producing its answer.
  static bool waitingForMeasurement = false;
  static unsigned long requestedAt = 0;
  static unsigned long lastStatusCheck = 0;
  static unsigned long lastCycleAt = 0;
  static bool firstCycle = true;

  if (!ready) return;
  const unsigned long now = millis();

  if (!waitingForMeasurement) {
    if (!firstCycle && now - lastCycleAt < 500) return;
    firstCycle = false;
    lastCycleAt = now;

    // 0x0A is the measurement-control register; writing 0x01 requests one
    // measurement. These are chip register values, not GPIO numbers.
    if (!writeRegister(0x0A, 0x01)) {
      Serial.println("Measurement request failed.");
      headingAvailable = false;
      resetShiftTracking();
      return;
    }

    requestedAt = millis();
    lastStatusCheck = requestedAt;
    waitingForMeasurement = true;
    return; // Check buttons again instead of waiting for the compass.
  }

  // A timeout cancels only the in-progress measurement. ready remains true,
  // so a later cycle can try again. Mark the heading unavailable immediately.
  if (now - requestedAt >= 100) {
    Serial.println("Measurement timed out.");
    headingAvailable = false;
    resetShiftTracking();
    waitingForMeasurement = false;
    return;
  }

  // Check status every 5 ms, leaving the bus idle between checks.
  if (now - lastStatusCheck < 5) return;
  lastStatusCheck = now;

  uint8_t status;
  if (!readRegisters(0x02, &status, 1)) {
    Serial.println("Compass status read failed.");
    headingAvailable = false;
    resetShiftTracking();
    waitingForMeasurement = false;
    return;
  }
  // & here is bitwise AND, not an address/reference: mask all bits except
  // bit 0 (the data-ready flag). ! makes zero mean "not ready yet".
  if (!(status & 0x01)) return; // Not ready; try on a later loop pass.

  waitingForMeasurement = false;
  // Three axes each occupy two adjacent registers, hence six bytes total:
  // [X low, X high, Y low, Y high, Z low, Z high], starting at register 0x03.
  // The caller chooses that length; it is not sent as a separate chip command.
  uint8_t data[6];
  if (!readRegisters(0x03, data, 6)) {
    Serial.println("Compass measurement read failed.");
    headingAvailable = false;
    resetShiftTracking();
    return;
  }

  // Array indices start at 0. Decode only after the complete read succeeds.
  // Z is received too, but this simple level-compass calculation uses X/Y.
  const int16_t x = signedValue(data[0], data[1]);
  const int16_t y = signedValue(data[2], data[3]);
  // const int16_t z = signedValue(data[4], data[5]); // Restore with X/Y/Z debug print.

  // Serial.printf("X: %d   Y: %d   Z: %d\n", x, y, z);
  if (x == 0 && y == 0) {
    Serial.println("Sensor angle unavailable: X and Y are zero.");
    headingAvailable = false;
    resetShiftTracking();
    return;
  }

  // atan2(y,x) finds the magnetic vector's angle, including its quadrant.
  // It returns radians: multiply by 180/PI for degrees, then wrap negatives.
  // Both X/Y zero would have no usable direction, so that case returned above.
  // This calculation does not calibrate magnetism, correct mounting, or heel.
  float degrees = float(atan2(y, x) * 180.0 / PI);
  if (degrees < 0) degrees += 360.0f;

  currentHeading = degrees;
  headingUpdatedAt = millis();
  headingAvailable = true;
  
  // Serial.printf("Heading: %.1f degrees\n", degrees);

  // && short-circuits: the second condition is checked only if the first
  // is true. That avoids reading ->saved through a null pointer.
  // *activeTack supplies the selected record itself to headingDifference().
  if (activeTack != nullptr && activeTack->saved) {
    float change = headingDifference(currentHeading, *activeTack);

    // With clockwise-increasing angles, positive means lifted on port.
    // Reverse the sign on starboard so the same label rules apply.
    if (activeTack == &starboardTack) {
      change = -change;
    }

    updateShiftStatus(change, headingUpdatedAt);

    const char *status;
    switch (shiftStatus) {
      case ShiftStatus::Lifted: status = "LIFTED"; break;
      case ShiftStatus::Headed: status = "HEADED"; break;
      case ShiftStatus::Pending: status = "CHANGE PENDING"; break;
      default: status = "ON REFERENCE"; break;
    }

    // The label supplies the direction; display only the positive magnitude.
    // fabsf gives the nonnegative magnitude. The text label already tells
    // the sailor whether the change is headed or lifted for this tack.
    Serial.printf("%s: %s %.1f degrees\n",
                  activeTack->name, status, fabsf(change));
  }
}

// Build display data from the same compass/reference state used by Serial.
// GPS freshness is independent of compass availability.
// Prepare a value-only description of what should be displayed. The renderer
// receives it rather than reading buttons/sensors or changing sailing state.
// Different failures select different modes; GPS can still display speed when
// compass data is unavailable. The saved wind estimate is independent of
// selecting an unsaved opposite tack.
DisplayState buildDisplayState(unsigned long now) {
  DisplayState screen;
  screen.showNgz = showNgz;
  screen.windEstimateValid = windEstimateAvailable;
  screen.windReferenceStarboard = windReferenceStarboard;
  screen.windFrom = estimatedWindFrom;
  screen.closeHauledAngle = kCloseHauledAngleDegrees;
  screen.gps = getGpsReading(now);
  screen.neutralDegrees = kNeutralDegrees;
  // ?: chooses a safe fallback when there is no selected tack. References
  // are guarded similarly. Strings are fixed labels, not newly allocated text.
  screen.tackName = activeTack == nullptr ? "SELECT TACK" : activeTack->name;
  screen.referenceSaved = activeTack != nullptr && activeTack->saved;
  screen.reference = activeTack == nullptr ? 0.0f : activeTack->heading;
  screen.headingValid = headingAvailable && now - headingUpdatedAt < 1000;
  screen.heading = currentHeading;

  if (!ready || !screen.headingValid) {
    screen.mode = DisplayMode::CompassLost;
  } else if (activeTack == nullptr) {
    screen.mode = DisplayMode::SelectTack;
  } else if (!activeTack->saved) {
    screen.mode = DisplayMode::SetReference;
  } else {
    screen.reference = activeTack->heading;
    screen.change = headingDifference(currentHeading, *activeTack);
    if (activeTack == &starboardTack) screen.change = -screen.change;

    // A just-selected reference may not have had a new compass sample yet.
    // Show pending instead of falsely declaring a large change neutral.
    switch (shiftStatus) {
      case ShiftStatus::Lifted: screen.mode = DisplayMode::Lifted; break;
      case ShiftStatus::Headed: screen.mode = DisplayMode::Headed; break;
      case ShiftStatus::Pending: screen.mode = DisplayMode::Pending; break;
      default:
        screen.mode = fabsf(screen.change) <= kNeutralDegrees
                          ? DisplayMode::OnReference : DisplayMode::Pending;
        break;
    }
  }
  return screen;
}

// Arduino repeats this function. There is no long delay here: each service
// function does a small amount of work, then gives the others a turn. GPS input
// is drained frequently so bytes arriving during a TFT transfer do not pile up.
void loop() {
  serviceGps();
  checkButtons();
  updateCompass();
  serviceGps();
  checkButtons();
  serviceDisplay(buildDisplayState(millis()));
  serviceGps();
  checkButtons();
  yield(); // Let the ESP8266 service its background work.
}
