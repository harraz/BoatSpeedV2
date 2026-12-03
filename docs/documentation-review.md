# Documentation review - December 2, 2026

## Scope and result

Reviewed all five existing project Markdown files, excluding vendored `.pio` dependencies and Git internals, against `src/main.cpp`, `src/gps.cpp`, `src/display.cpp`, their headers, and `platformio.ini`. Reviewed the enclosure README against its Python launcher, geometry parameters, and component/assembly assets. This was a documentation review, not a new hardware or CAD validation run.

| Existing file | Result |
| --- | --- |
| `development-setup.md` | Replaced obsolete starter instructions/output with the integrated project's files, complete TFT/library configuration, include-metadata repair, upload, and current diagnostics. |
| `gps-connection.md` | Confirmed A0 button/D6 GPS wiring; corrected obsolete GPS FIX and placeholder screen wording; updated Ref tap/hold behavior and bench-validation status. |
| `ngz-view.md` | Confirmed implemented controls, wind signs, 40-degree assumption, RAM-only state, and missing-data behavior; added the current screen illustration and terminology. |
| `compass-code-explained.md` | Preserved the original numbered raw-reading sketch and explanations; added a prominent historical scope and Section 18 connecting it to today's nonblocking compass, angle calculation, controls, display, GPS, and NGZ. |
| `../cad/main_enclosure_v2/README.md` | Checked scripts, dimensions, assets, and rebuild paths; added the distinction between a four-button CAD concept and three implemented firmware controls. No geometry changed. |

New material: repository README/index, user manual, printable PDF, eight individual screen illustrations plus a setup pair, and manual-maintenance instructions/tools. The newly created Markdown was also checked for internal paths and current terminology.

## Behavior cross-check

| Item | Checked source behavior |
| --- | --- |
| Controller | D1 mini ESP8266; d1_mini environment |
| Compass | IST8310 at 0x0E, ID 0x10; current X/Y atan2 heading; no calibration/tilt or declination correction |
| Buttons | Port A0, Starboard D0, Ref D3; 25ms debounce; A0 threshold hysteresis |
| Ref controls | Save on short release; hold 1000ms toggles once without saving |
| Neutral band | Inclusive +/-5 degrees; screen STEADY, Serial ON REFERENCE |
| Shift declaration | Same-direction excursion outside band must persist 2000ms |
| Fresh compass | Reference-save and heading display require a sample younger than 1000ms |
| NGZ | Last successful save on either tack updates global wind; +/-40 degrees by tack; estimate fixed while steering; solid saved edge/dashed inferred edge |
| State retention | Tack references, wind estimate and view are RAM-only; reset after restart |
| GPS | Receive-only D6; NMEA checksum verification, baud trials, fresh position and speed required; SOG is ground speed |
| Missing GPS | Speed text replaced by GPS: NO DATA / GPS: CHECK LINK / GPS: WAIT FIX; freshness limit 3000ms |
| Display | Landscape 480 x 320; bold digital shift left, details right; alternate NGZ view; changed-field strip drawing |
| Enclosure | 120 x 110 x 60 mm v2 fit prototype; provisional allowances remain qualified |

## Verification and image provenance

The illustration generator compiles the current `src/display.cpp` with sample states and a software drawing adapter, using the installed TFT_eSPI font data. It records hashes of production source/configuration in `images/screen-manifest.json`. These are software-rendered illustrations, not physical TFT screenshots, GPS traces, or demonstrations of on-water accuracy.

The manual PDF is generated from the same Markdown and images. Its pages were rendered for visual inspection; local Markdown/image links and source-manifest hashes were checked. Production firmware was not changed or uploaded for this review. The enclosure was not rebuilt.

## External reference status

The PX4 IST8310 source, ArduPilot IST8310 source, ESP8266 Wire 3.1.2 source, ESP8266 I2C documentation, C++ integer synopsis, and TinyGPSPlus repository resolved during this review. The old TinyGPSPlus version-specific directory link could not be retrieved; the wiring guide now links the repository and still identifies the installed version as 1.1.0.

The NXP PDF and Arduino millis page did not expose their substantive content through the browsing tool during this check. Their existing official links are retained, but this review does not claim to have freshly verified their contents. The earlier manufacturer IST8310 datasheet URL remains explicitly marked unavailable in the tutorial, rather than being used as evidence.

## Remaining verification

- Actual-device NGZ view switching and graphics after the latest upload, followed by on-water evaluation.
- Magnetic-axis installation, calibration/interference, and heel behavior; no accuracy value is established by bench rotation.
- Actual GPS baud/protocol detection and reliability in the final wiring/enclosure installation.
- Display BL electrical specification, measured power consumption, battery/charger/power-switch implementation.
- Connector clearances, assembled fit, water resistance, and mounting loads. CAD allowances are not physical certifications.

To maintain this record, follow [manual maintenance](manual-maintenance.md). Do not change historical test results into claims about the current device without fresh evidence.
