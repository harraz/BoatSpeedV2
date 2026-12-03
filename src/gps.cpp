// GPS supplies speed over ground; the compass elsewhere supplies bow heading.
// This file receives the FW10's text messages, checks them with TinyGPSPlus,
// and gives the screen a small GpsReading record. It sends no GPS commands.
#include "gps.h"
#include <SoftwareSerial.h>
#include <TinyGPSPlus.h>

// An unnamed namespace keeps these names private to this .cpp file. Other
// files use the public functions declared in gps.h rather than these variables.
namespace {
// These objects are library-provided tools: gpsSerial receives bytes on a
// chosen GPIO; gps interprets NMEA (the receiver's standard text sentences).
SoftwareSerial gpsSerial;
TinyGPSPlus gps;
// Receive only: FW10 TX -> D6. No commands are sent to the GPS.
// [] declares an array of candidate serial rates, in bits per second. An
// index selects one entry. We try common rates rather than assume the module
// still has a particular factory setting. Fresh data and a detected link are
// separate: a working serial connection does not guarantee a satellite fix.
constexpr unsigned long baudRates[] = {115200, 9600, 38400, 57600, 19200};
constexpr unsigned long freshMs = 3000;
constexpr unsigned long baudTrialMs = 5000;
constexpr unsigned long linkTimeoutMs = 10000;
unsigned int baudIndex = 0; // Array position: 0 selects the first trial rate.
unsigned long baudStartedAt = 0; // Start time of the current rate trial.
unsigned long lastByteAt = 0; // Any received byte, even before a valid sentence.
unsigned long lastSentenceAt = 0; // Last checksum-verified complete sentence.
unsigned long trialChecksums = 0; // Successful-sentence count before this trial.
unsigned long lastLogAt = 0; // Last USB diagnostic message time.
unsigned long overflowCount = 0; // Number of observed receive-buffer overflows.
bool receivedBytes = false; // Did this trial receive any serial bytes?
bool baudLocked = false; // Have two valid sentences confirmed this rate?

// Start a new receive-rate trial. The checksum counter is cumulative, so we
// remember its current value and count only successful sentences in this trial.
void startBaud() {
  gpsSerial.end();
  // Buffer incoming edges while a screen strip is transferred over SPI.
  // Arguments: rate, 8 data bits/no parity/1 stop bit, RX pin D6, TX=-1
  // (disabled), non-inverted signaling, 256 received-byte slots, and 2048
  // signal-transition slots. Those buffers absorb input between service calls.
  gpsSerial.begin(baudRates[baudIndex], SWSERIAL_8N1, D6, -1, false, 256, 2048);
  baudStartedAt = millis();
  trialChecksums = gps.passedChecksum();
  baudLocked = false;
  receivedBytes = false;
  Serial.printf("GPS: trying %lu baud on D6\n", baudRates[baudIndex]);
}
} // namespace

void beginGps() {
  startBaud(); // Call AFTER TFT initialization, which also configures D6.
}

// Return a record by value (a small copy). Its header defaults to NoData,
// speedValid=false, so an early return cannot invent a speed of zero as a fix.
// now is the caller's current millisecond time; age() is the library's elapsed
// time since that particular GPS field was last updated.
GpsReading getGpsReading(unsigned long now) {
  GpsReading reading;
  if (!receivedBytes || now - lastByteAt >= freshMs) return reading;
  if (!baudLocked || now - lastSentenceAt >= freshMs) {
    reading.status = GpsStatus::CheckingLink;
    return reading;
  }
  reading.status = GpsStatus::WaitingForFix;
  // Valid position and speed must both be recent. Bytes alone are not a fix.
  // isValid() alone can remain true after reception stops. Also check ages:
  // both location and speed must be younger than three seconds. && requires
  // every test to pass before the numbers are used.
  if (gps.location.isValid() && gps.location.age() < freshMs &&
      gps.speed.isValid() && gps.speed.age() < freshMs) {
    // The library calculates knots as double (a floating-point type). Keep
    // that result for validation, then convert to float for our display record.
    // isfinite rejects NaN/infinity; the upper limit fits the screen format.
    const double knots = gps.speed.knots();
    if (isfinite(knots) && knots >= 0.0 && knots <= 99.9) {
      reading.speedValid = true;
      reading.knots = float(knots);
      reading.status = GpsStatus::Fix;
    }
  }
  return reading;
}

// Called repeatedly from loop(), never waits for a complete GPS sentence.
// The library remembers partly received sentences between calls.
void serviceGps() {
  // Bound each pass so heavy GPS output cannot starve the buttons.
  unsigned int budget = 256;
  // Post-decrement budget-- uses the old count for this test, then subtracts
  // one. Stop after at most 256 read attempts even if data keeps arriving.
  // available() reports queued input; read() returns int so -1 can signal none.
  while (budget-- && gpsSerial.available()) {
    const int data = gpsSerial.read();
    if (data < 0) break;
    receivedBytes = true;
    lastByteAt = millis();
    // encode() returns true only for a complete sentence with a good checksum.
    // char(data) converts this byte to the character expected by the parser.
    // A checksum is an error-detection total carried in a sentence: only a
    // matching complete sentence makes encode() return true, even without a fix.
    if (gps.encode(char(data))) {
      lastSentenceAt = millis();
      // Require two valid sentences before accepting a baud rate.
      if (!baudLocked && gps.passedChecksum() - trialChecksums >= 2) {
        baudLocked = true;
        Serial.printf("GPS: NMEA detected at %lu baud\n", baudRates[baudIndex]);
      }
    }
  }
  // Overflow means more input arrived than could be held in the buffers;
  // at least some receive information was lost. Count it for troubleshooting.
  if (gpsSerial.overflow()) ++overflowCount;

  const unsigned long now = millis();
  if ((!baudLocked && now - baudStartedAt >= baudTrialMs) ||
      (baudLocked && now - lastSentenceAt >= linkTimeoutMs)) {
    // sizeof(array)/sizeof(one entry) is the number of array entries.
    // % is remainder: after the last entry, the next index wraps back to 0.
    // No valid link yet -> try after 5s; previously locked link lost -> after 10s.
    baudIndex = (baudIndex + 1) % (sizeof(baudRates) / sizeof(baudRates[0]));
    startBaud();
  }

  // One concise diagnostic per two seconds; no raw GPS stream on USB.
  if (now - lastLogAt >= 2000) {
    lastLogAt = now;
    const GpsReading reading = getGpsReading(now);
    // const char * points to one of these fixed message strings. Assigning a
    // different label chooses text; it does not allocate a new text buffer.
    const char *status = "no serial data";
    if (reading.status == GpsStatus::CheckingLink) status = "checking baud / NMEA output";
    if (reading.status == GpsStatus::WaitingForFix) status = "waiting for fix";
    if (reading.status == GpsStatus::Fix) status = "fix";
    // printf placeholders must match argument types: %s=text, %lu=unsigned
    // long. static_cast<unsigned long> makes the library counters match %lu.
    // Only print the speed if valid; unavailable is different from stationary.
    Serial.printf("GPS: %s; baud=%lu; valid=%lu; errors=%lu; overflows=%lu",
                  status, baudRates[baudIndex],
                  static_cast<unsigned long>(gps.passedChecksum()),
                  static_cast<unsigned long>(gps.failedChecksum()), overflowCount);
    if (reading.speedValid) Serial.printf("; SOG=%.1f kn", reading.knots);
    Serial.println();
  }
}
