#include "display.h"
#include <TFT_eSPI.h>
#include <string.h>

namespace {
TFT_eSPI tft;
TFT_eSprite strip(&tft);
constexpr int width = 480;
constexpr int stripHeight = 16;
constexpr unsigned long refreshMs = 250; // At most four display updates/second.
constexpr uint16_t background = TFT_WHITE;
constexpr uint16_t ink = TFT_BLACK;
constexpr uint16_t muted = 0x52EC;
constexpr uint16_t lifted = 0x03A9;
constexpr uint16_t headed = 0xB0E5;
constexpr uint16_t pending = 0x9BE0;

// Each field has its own rectangle, which never overlaps another field.
// Only changed fields are transferred to the TFT; labels/dividers stay put.
struct Field {
  int x, y, width, height, font, size;
  bool degree;
};
enum FieldId { Shift, Tack, Status, Heading, Reference, Speed, FieldCount };
const Field fields[FieldCount] = {
  {0,   0, 240,320, 4,10, false}, // Full-height shift, custom tall digits
  {241, 0, 239, 28, 4, 1, false},
  {241,28, 239, 64, 2, 3, false},
  {241,108,239, 82, 4, 3, true }, // Compass and SOG share the same 78px font
  {241,292,239, 28, 2, 1, false}, // Compact saved-reference confirmation
  {241,208,239, 82, 4, 3, false}
};
struct FieldText {
  char value[64] = "";
  uint16_t color = ink;
};
FieldText target[FieldCount];
FieldText displayed[FieldCount];
// Quantize the graphic to whole degrees, like the compass number.
struct NgzFrame {
  bool show = false, windValid = false, headingValid = false, starboardReference = false;
  int windFrom = 0, heading = 0, angle = 40;
};
NgzFrame targetNgz, displayedNgz;

bool sameNgz(const NgzFrame &a, const NgzFrame &b) {
  return a.show == b.show && a.windValid == b.windValid &&
      a.headingValid == b.headingValid && a.starboardReference == b.starboardReference &&
      a.windFrom == b.windFrom && a.heading == b.heading && a.angle == b.angle;
}

bool drawn[FieldCount] = {};
bool available = false;
bool painting = false;
unsigned long lastFrameAt = 0;
bool firstFrame = true;
int fieldIndex = 0;
int fieldRow = 0;

void setField(FieldId id, const char *value, uint16_t color = ink) {
  snprintf(target[id].value, sizeof(target[id].value), "%s", value);
  target[id].color = color;
}

void prepareFields(const DisplayState &state) {
  targetNgz.show = state.showNgz;
  targetNgz.windValid = state.windEstimateValid;
  targetNgz.headingValid = state.headingValid;
  targetNgz.starboardReference = state.windReferenceStarboard;
  targetNgz.windFrom = int(lroundf(state.windFrom)) % 360;
  targetNgz.heading = int(lroundf(state.heading)) % 360;
  targetNgz.angle = constrain(int(lroundf(state.closeHauledAngle)), 1, 85);
  char value[64];
  setField(Tack, state.tackName);
  if (state.headingValid) {
    snprintf(value, sizeof(value), "%03d", int(lroundf(state.heading)) % 360);
  } else snprintf(value, sizeof(value), "--");
  setField(Heading, value);

  const bool comparison = state.mode == DisplayMode::OnReference ||
      state.mode == DisplayMode::Pending || state.mode == DisplayMode::Lifted ||
      state.mode == DisplayMode::Headed;
  // Compare the formatted text, not raw floating-point values: 7.1 -> 7.2
  // does not repaint a field that still displays 7 degrees.
  if (comparison) snprintf(value, sizeof(value), "%.0f", fabsf(state.change));
  else snprintf(value, sizeof(value), "--");
  setField(Shift, value);

  const char *status = "STEADY";
  uint16_t color = ink;
  switch (state.mode) {
    case DisplayMode::SelectTack: status = "SELECT\nTACK"; break;
    case DisplayMode::SetReference: status = "PRESS\nREF"; color = pending; break;
    case DisplayMode::CompassLost: status = "COMPASS\nLOST"; color = headed; break;
    case DisplayMode::Pending: status = "SHIFT\nPENDING"; color = pending; break;
    case DisplayMode::Lifted: status = "LIFTED"; color = lifted; break;
    case DisplayMode::Headed: status = "HEADED"; color = headed; break;
    default: break;
  }
  setField(Status, status, color);

  if (state.referenceSaved) {
    snprintf(value, sizeof(value), "REF SAVED %03d M",
             int(lroundf(state.reference)) % 360);
  } else if (state.mode == DisplayMode::SelectTack) {
    snprintf(value, sizeof(value), "Select tack, then press Ref");
  } else {
    snprintf(value, sizeof(value), "REF NOT SAVED: press Ref");
  }
  setField(Reference, value, muted);

  if (state.gps.speedValid) {
    snprintf(value, sizeof(value), "%.1f", state.gps.knots);
  } else {
    switch (state.gps.status) {
      case GpsStatus::CheckingLink: snprintf(value, sizeof(value), "GPS: CHECK LINK"); break;
      case GpsStatus::WaitingForFix: snprintf(value, sizeof(value), "GPS: WAIT FIX"); break;
      default: snprintf(value, sizeof(value), "GPS: NO DATA"); break;
    }
  }
  setField(Speed, value, ink);

}

bool changed(int index) {
  if (index == Shift && (targetNgz.show != displayedNgz.show ||
      (targetNgz.show && !sameNgz(targetNgz, displayedNgz)))) return true;
  return !drawn[index] || displayed[index].color != target[index].color ||
      strcmp(displayed[index].value, target[index].value) != 0;
}

// Seven-segment digits use almost the whole 320-pixel screen height.
// Width adapts to one, two, or three digits without reducing their height.
void paintLargeShift(const char *value) {
  static const uint8_t segments[10] = {
    0x3F, 0x06, 0x5B, 0x4F, 0x66, 0x6D, 0x7D, 0x07, 0x7F, 0x6F
  }; // Bits: top, upper-right, lower-right, bottom, lower-left, upper-left, middle.
  const int count = strlen(value);
  constexpr int gap = 8;
  const int digitWidth = count == 1 ? 180 : (220 - gap * (count - 1)) / count;
  constexpr int digitHeight = 264;
  // Preserve bold strokes for 1-2 digits; narrow them for 3-digit values.
  // Each horizontal segment must remain wider than its rounded ends.
  const int thickness = digitWidth / 4 < 24 ? digitWidth / 4 : 24;
  const int left = (240 - (digitWidth * count + gap * (count - 1))) / 2;
  constexpr int top = 32;
  for (int i = 0; i < count; ++i) {
    const int x = left + i * (digitWidth + gap);
    const uint8_t mask = segments[value[i] - '0'];
    // Rectangles are clipped to the current RAM strip by the sprite library.
    auto segment = [&](int bit, int sx, int sy, int w, int h) {
      if (mask & (1 << bit)) {
        const int shorterSide = w < h ? w : h;
        const int radius = thickness / 2 < shorterSide / 2
                               ? thickness / 2 : shorterSide / 2;
        strip.fillRoundRect(x + sx, top + sy - fieldRow, w, h, radius, ink);
      }
    };
    segment(0, thickness, 0, digitWidth - 2 * thickness, thickness);
    segment(1, digitWidth - thickness, thickness, thickness, digitHeight / 2 - thickness);
    segment(2, digitWidth - thickness, digitHeight / 2, thickness, digitHeight / 2 - thickness);
    segment(3, thickness, digitHeight - thickness, digitWidth - 2 * thickness, thickness);
    segment(4, 0, digitHeight / 2, thickness, digitHeight / 2 - thickness);
    segment(5, 0, thickness, thickness, digitHeight / 2 - thickness);
    segment(6, thickness, (digitHeight - thickness) / 2, digitWidth - 2 * thickness, thickness);
  }
  strip.drawCircle(226, 17 - fieldRow, 7, ink);
}

void ngzText(const char *value, int x, int y, int font, int size, uint16_t color = ink) {
  strip.setTextFont(font);
  strip.setTextSize(size);
  strip.setTextColor(color, background);
  if (y + strip.fontHeight() > fieldRow && y < fieldRow + stripHeight)
    strip.drawCentreString(value, x, y - fieldRow, font);
}

void ngzLine(int x1, int y1, int x2, int y2, uint16_t color, bool dashed = false) {
  if (!dashed) {
    strip.drawLine(x1, y1 - fieldRow, x2, y2 - fieldRow, color);
    return;
  }
  for (int step = 0; step < 20; step += 2) {
    strip.drawLine(x1 + (x2 - x1) * step / 20,
                   y1 + (y2 - y1) * step / 20 - fieldRow,
                   x1 + (x2 - x1) * (step + 1) / 20,
                   y1 + (y2 - y1) * (step + 1) / 20 - fieldRow, color);
  }
}

void paintNgz() {
  ngzText("EST. NGZ", 120, 4, 4, 1);
  if (!targetNgz.windValid) {
    ngzText("Select a tack", 120, 104, 2, 1);
    ngzText("Settle close-hauled", 120, 132, 2, 1);
    ngzText("Tap Ref to estimate wind", 120, 160, 2, 1);
    ngzText("Hold Ref: change view", 120, 284, 2, 1, muted);
    return;
  }
  char label[48];
  snprintf(label, sizeof(label), "WIND FROM %03d M", targetNgz.windFrom);
  ngzText(label, 120, 43, 2, 1, 0x1B73);
  ngzLine(120, 68, 120, 94, 0x1B73);
  strip.fillTriangle(120, 100 - fieldRow, 115, 91 - fieldRow, 125, 91 - fieldRow, 0x1B73);

  // Wind-up diagram: the saved estimate is at the top. The boat rotates
  // using live compass heading; steering does NOT update the wind estimate.
  constexpr int cx = 120, cy = 253, radius = 158;
  const float angle = targetNgz.angle * PI / 180.0f;
  const int dx = lroundf(sinf(angle) * radius);
  const int edgeY = cy - lroundf(cosf(angle) * radius);
  strip.fillTriangle(cx, cy - fieldRow, cx - dx, edgeY - fieldRow,
                     cx + dx, edgeY - fieldRow, 0xE73C);
  ngzLine(cx, cy, cx - dx, edgeY, ink, !targetNgz.starboardReference);
  ngzLine(cx, cy, cx + dx, edgeY, ink, targetNgz.starboardReference);
  const int leftBearing = (targetNgz.windFrom - targetNgz.angle + 360) % 360;
  const int rightBearing = (targetNgz.windFrom + targetNgz.angle) % 360;
  snprintf(label, sizeof(label), "%03d", leftBearing);
  ngzText(label, 35, 110, 2, 1);
  snprintf(label, sizeof(label), "%03d", rightBearing);
  ngzText(label, 205, 110, 2, 1);
  ngzText("NO-GO", 120, 163, 4, 1);
  ngzText("ZONE", 120, 193, 4, 1);

  if (targetNgz.headingValid) {
    const float relative = (targetNgz.heading - targetNgz.windFrom) * PI / 180.0f;
    const float sn = sinf(relative), cs = cosf(relative);
    auto x = [&](int sx, int sy) { return cx + int(lroundf(sx * cs - sy * sn)); };
    auto y = [&](int sx, int sy) { return cy + int(lroundf(sx * sn + sy * cs)) - fieldRow; };
    strip.fillTriangle(x(0,-26), y(0,-26), x(10,0), y(10,0), x(-10,0), y(-10,0), lifted);
    strip.fillTriangle(x(-10,0), y(-10,0), x(10,0), y(10,0), x(9,15), y(9,15), lifted);
    strip.fillTriangle(x(-10,0), y(-10,0), x(9,15), y(9,15), x(-9,15), y(-9,15), lifted);
    snprintf(label, sizeof(label), "SHIFT %.3s deg", target[Shift].value);
    ngzText(label, 120, 286, 4, 1);
  } else {
    ngzText("COMPASS LOST", 120, 286, 2, 1, headed);
  }
}

// Split short messages into lines and choose the largest size that fits.
// Compact text on the right is sized to fit; large shift digits are separate.
void paintFieldStrip() {
  const Field &field = fields[fieldIndex];
  strip.fillSprite(background); // Clear RAM only, never blank the TFT first.
  strip.setTextFont(field.font);
  strip.setTextColor(target[fieldIndex].color, background);
  const char *largeValue = target[fieldIndex].value;
  bool largeNumber = fieldIndex == Shift && largeValue[0] != '\0';
  for (const char *c = largeValue; *c; ++c) {
    if (*c < '0' || *c > '9') largeNumber = false;
  }
  if (fieldIndex == Shift && targetNgz.show) {
    paintNgz();
  } else if (largeNumber) {
    paintLargeShift(largeValue);
  } else {
  char lines[3][64] = {};
  int count = 0;
  const char *source = target[fieldIndex].value;
  do {
    const char *end = strchr(source, '\n');
    const size_t length = end ? size_t(end - source) : strlen(source);
    const size_t copied = length < sizeof(lines[0]) - 1 ? length : sizeof(lines[0]) - 1;
    memcpy(lines[count], source, copied);
    lines[count][copied] = '\0';
    ++count;
    if (!end) break;
    source = end + 1;
  } while (count < 3);
  const bool numericDegrees = field.degree && count == 1 &&
      target[fieldIndex].value[0] >= '0' && target[fieldIndex].value[0] <= '9';
  constexpr int extraWidth = 20;
  // Embolden the scalable font with a second transparent pass 2px to the right.
  // Both numeric fields use font 4, size 3; labels keep the smaller type.
  const bool bold = fieldIndex == Heading || fieldIndex == Speed;
  const int boldWidth = bold ? 2 : 0;
  int size = field.size;
  for (; size > 1; --size) {
    strip.setTextSize(size);
    bool fits = strip.fontHeight() * count <= field.height;
    for (int i = 0; i < count; ++i) {
      if (strip.textWidth(lines[i], field.font) + (numericDegrees ? extraWidth : 0) + boldWidth > field.width)
        fits = false;
    }
    if (fits) break;
  }
  strip.setTextSize(size);
  if (bold) strip.setTextColor(target[fieldIndex].color); // Transparent background.
  const int lineHeight = strip.fontHeight();
  const int firstY = (field.height - lineHeight * count) / 2 - fieldRow;
  for (int i = 0; i < count; ++i) {
    const int y = firstY + i * lineHeight;
    if (numericDegrees) {
      const int textWidth = strip.textWidth(lines[i], field.font);
      const int left = (field.width - textWidth - extraWidth - boldWidth) / 2;
      strip.drawString(lines[i], left, y, field.font);
      if (bold) strip.drawString(lines[i], left + boldWidth, y, field.font);
      strip.drawCircle(left + textWidth + 10, y + 10, 6, target[fieldIndex].color);
      if (bold) strip.drawCircle(left + textWidth + 10, y + 10, 5, target[fieldIndex].color);
    } else {
      if (bold) {
        const int left = (field.width - strip.textWidth(lines[i], field.font) - boldWidth) / 2;
        strip.drawString(lines[i], left, y, field.font);
        strip.drawString(lines[i], left + boldWidth, y, field.font);
      } else {
        strip.drawCentreString(lines[i], field.width / 2, y, field.font);
      }
    }
  }
  }
  const int remaining = field.height - fieldRow;
  const int rows = remaining < stripHeight ? remaining : stripHeight;
  // Crop the shared buffer to this field, retaining short SPI transfers.
  strip.pushSprite(field.x, field.y + fieldRow, 0, 0, field.width, rows);
  fieldRow += rows;
  if (fieldRow >= field.height) {
    if (fieldIndex == Shift) displayedNgz = targetNgz;
    displayed[fieldIndex] = target[fieldIndex];
    drawn[fieldIndex] = true;
    ++fieldIndex;
    fieldRow = 0;
  }
}
} // namespace

bool beginDisplay() {
  tft.init();
  tft.setRotation(1);
  tft.fillScreen(background); // The only full-screen clear: startup.
  tft.setTextColor(muted, background);
  tft.drawCentreString("COMPASS HDG M", 360, 92, 2);
  tft.drawCentreString("SOG kn", 360, 192, 2);
  tft.drawFastVLine(240, 0, 320, 0xDEFB);
  strip.setColorDepth(16);
  available = strip.createSprite(width, stripHeight) != nullptr;
  firstFrame = true;
  painting = false;
  memset(drawn, 0, sizeof(drawn));
  if (!available) {
    tft.setTextColor(TFT_RED, background);
    tft.drawCentreString("Display buffer unavailable", width / 2, 140, 2);
    Serial.println("Display buffer allocation failed.");
  }
  return available;
}

void serviceDisplay(const DisplayState &state) {
  if (!available) return;
  if (!painting) {
    if (!firstFrame && millis() - lastFrameAt < refreshMs) return;
    firstFrame = false;
    lastFrameAt = millis();
    prepareFields(state); // Snapshot visible text while changed fields are drawn.
    fieldIndex = 0;
    fieldRow = 0;
    painting = true;
  }
  while (fieldIndex < FieldCount && !changed(fieldIndex)) ++fieldIndex;
  if (fieldIndex == FieldCount) {
    painting = false;
    return;
  }
  // One small strip per loop; GPS and button processing run between transfers.
  paintFieldStrip();
  if (fieldIndex == FieldCount) painting = false;
}
