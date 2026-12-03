# BoatSpeed v2 development setup

Reviewed December 2, 2026. This guide builds the **current instrument**, not the original serial-only starter. For operation, see the [user manual](user-manual.md).

## 1. Install the tools

Install Git, VS Code, and its **PlatformIO IDE** extension. Allow PlatformIO's setup to finish, then reload VS Code if prompted. Use a USB data cable; a charge-only cable can power the D1 mini without exposing a serial port.

The hardware target is the **Hosyond D1 mini ESP8266 / ESP-12F**, configured as `d1_mini`. Do not select an ESP32 environment.

## 2. Open the correct repository

Clone the v2 remote using its actual URL, then use **File > Open Folder** to open the directory containing both `.git` and `platformio.ini`. This installation uses:

```text
/home/harraz/projects/BoatSpeedV2/BoatSpeedV2
```

Other contributors use their own clone path. Do not open the original BoatSpeed v1 project by mistake. An **Untitled Workspace** is an unsaved VS Code workspace name, not a Git failure; opening this single project folder avoids ambiguity.

The PlatformIO project already exists. **Do not create a second project inside it.** A new empty repository would need the Arduino framework and the WeMos D1 R2 and mini board target, but that wizard step is unnecessary for this clone.

## 3. Recognize the files

```text
platformio.ini           Board, libraries, TFT SPI pins
src/main.cpp             Buttons, compass, tack references, wind estimate
src/gps.cpp              GPS UART input and NMEA parsing
src/display.cpp          Large-number and NGZ views
include/display.h        Data passed to the renderer
include/gps.h            GPS interface
README.md                Documentation index
docs/                    User manual, wiring, learning guides, illustrations
cad/main_enclosure_v2/   Enclosure Python source and its own README
tools/                   Manual illustration/PDF generation
output/pdf/              Printable user manual
```

PlatformIO generates `.pio/`; do not commit it. `include/` now contains required headers, so it is part of the current project rather than an optional empty starter folder.

## 4. Configuration

The current configuration is below. Keep the TFT flags: they apply to TFT_eSPI itself as well as application code.

```ini
[env:d1_mini]
platform = espressif8266
board = d1_mini
framework = arduino
monitor_speed = 115200

; Display settings apply to the library as well as main.cpp.
lib_deps =
    bodmer/TFT_eSPI@2.5.43
    mikalhart/TinyGPSPlus@1.1.0

build_flags =
    -D USER_SETUP_LOADED=1
    -D ST7796_DRIVER=1
    -D TFT_WIDTH=320
    -D TFT_HEIGHT=480
    -D TFT_MISO=-1
    -D TFT_MOSI=13
    -D TFT_SCLK=14
    -D TFT_CS=15
    -D TFT_DC=2
    -D TFT_RST=-1
    -D LOAD_GLCD=1
    -D LOAD_FONT2=1
    -D LOAD_FONT4=1
    -D SPI_FREQUENCY=10000000
```

TFT_eSPI is pinned to 2.5.43 and TinyGPSPlus to 1.1.0. The ESP8266 framework supplies Wire and EspSoftwareSerial. The platform is not version-pinned; the checked installation uses Espressif 8266 platform 4.2.1 and Arduino ESP8266 framework 3.1.2. Future clean installations can resolve a newer platform.

## 5. Build

Use **PlatformIO > PROJECT TASKS > d1_mini > General > Build**, or run from the repository root:

```bash
pio run -e d1_mini
```

On this machine, if `pio` is not on PATH:

```bash
/home/harraz/.platformio/penv/bin/platformio run -e d1_mini
```

The first build downloads dependencies. SUCCESS verifies compilation, not hardware behavior. The TFT_eSPI warning that TOUCH_CS is undefined is expected: there is no configured touchscreen.

## 6. Fix VS Code include errors

If the build succeeds but VS Code flags `#include` lines, regenerate PlatformIO's IDE metadata:

```bash
pio project init --ide vscode --environment d1_mini
```

Then run **Developer: Reload Window** from Ctrl+Shift+P if necessary. The generated include paths need both `include/` and the library directories. Do not hand-edit `.vscode/c_cpp_properties.json`; PlatformIO regenerates it.

## 7. Detect the board and upload

```bash
pio device list
```

Use the actual detected port; `/dev/ttyUSB0` is only a common Linux example. If none appears, check the data cable, USB port, and the board's USB-serial driver. A power LED alone does not prove USB communication. If the port exists but permission is denied, check the operating system's serial-access group rather than running the IDE as root.

Close all serial monitors/watchers, release Ref, and upload:

```bash
pio run -e d1_mini --target upload
```

Full command for this installation:

```bash
/home/harraz/.platformio/penv/bin/platformio run -e d1_mini --target upload
```

If automatic selection fails, append `--upload-port /dev/ttyUSB0`, substituting the detected port. Ref uses GPIO0 and must be released at startup/reset. TFT CS and DC also use boot-sensitive pins; follow the [wiring guide](gps-connection.md). If upload fails only with peripherals attached, power off and inspect wiring/power rather than changing random GPIOs.

## 8. Read serial diagnostics

```bash
pio device monitor -b 115200 --port /dev/ttyUSB0
```

A different port may be required. The instrument no longer prints `D1 mini running`. Current output includes:

```text
Ref: tap/release to save; hold 1 second to change view without saving.
GPS: trying 115200 baud on D6
```

GPS diagnostics follow about every two seconds. Successful detection prints `GPS: NMEA detected at ... baud`. Selecting a tack prints `Port selected` or `Starboard selected`; a successful tap/release prints the saved heading. With a saved selected-tack reference, shift messages print about every compass cycle. Serial uses ON REFERENCE where the screen says STEADY.

A brief unreadable boot message can precede sketch output. Exit the monitor with Ctrl+C before uploading again. If startup compass identification fails, correct the connection and reset: initialization is not automatically retried.

## 9. Verify operation and save work

Follow the [manual's startup procedure](user-manual.md) and [NGZ checks](ngz-view.md). Compass measurements are attempted about every 500ms; screen updates are limited to four per second and only changed fields are transferred. Neither rate implies calibrated heading accuracy.

Review `git status --short` and `git diff` before staging the intended changes. Keep `.pio/`, build files, and generated VS Code machine paths ignored. Include application headers, documentation images, and the intended manual outputs when committing documentation. Commit and push only after reviewing the staged changes.

The initial starter build on November 21, 2026 is historical. The current firmware adds the TFT, three buttons, GPS, per-tack references, shift persistence, and estimated NGZ. Software checks and user-reported bench operation do not establish waterproofing or on-water accuracy.
