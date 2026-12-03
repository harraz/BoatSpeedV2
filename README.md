# BoatSpeed v2

An ESP8266 sailing-instrument prototype for an ILCA/Laser: compass heading, GPS speed over ground, selected-tack heading changes, and an estimated no-go-zone (NGZ) view.

Documentation reviewed against the firmware on **December 2, 2026**. The current controller is a **Hosyond D1 mini ESP8266**, not an ESP32. This is the v2 project, separate from BoatSpeed v1.

## Start here

- [User manual with screen illustrations](docs/user-manual.md)
- [Printable user manual](output/pdf/BoatSpeed-v2-user-manual.pdf)
- [Developer setup, build, upload, and serial monitor](docs/development-setup.md)
- [Full wiring and GPS connection](docs/gps-connection.md)
- [NGZ controls, assumptions, and checks](docs/ngz-view.md)
- [Compass/I2C learning guide and current-firmware bridge](docs/compass-code-explained.md)
- [Enclosure v2 source and rebuild guide](cad/main_enclosure_v2/README.md)
- [Documentation review and remaining verification](docs/documentation-review.md)

## Current behavior

Select Port or Starboard; settle close-hauled; tap and release Ref to save that tack's compass heading. Hold Ref for one second to change between the large-number and estimated-NGZ views without saving. The screen labels the inclusive +/-5 degree band STEADY and requires a shift beyond that band to persist for two seconds before showing LIFTED or HEADED.

The NGZ assumes a 40-degree close-hauled angle. It updates estimated wind only when a reference is saved. References, estimate, and selected view reset after power-off or reset. No wind sensor, tilt compensation, automatic tack selection, or destination/layline calculation is implemented.

## Build and upload

From the folder containing `platformio.ini`:

```bash
pio run -e d1_mini
pio run -e d1_mini --target upload
```

Close the serial monitor before uploading. See the setup guide for this machine's full PlatformIO path and serial-port detection.

## Source and illustrations

`src/main.cpp` handles compass, buttons, references, and wind estimation. `src/gps.cpp` handles receive-only GPS. `src/display.cpp` draws the two screens; `include/` defines their shared data.

Manual images use sample states rendered through the current display code and a software drawing adapter. They are **illustrations, not photographs or captures from the physical TFT**. Regenerate them after changing display behavior:

```bash
python3 tools/render_manual_screens.py
```

This needs g++ and Pillow after a PlatformIO build has installed TFT_eSPI. See [manual maintenance](docs/manual-maintenance.md) for PDF generation and checks.

The CAD contains a four-button enclosure concept, including POWER; the firmware operates three control buttons. Housing fit, battery/charging integration, waterproofing, and on-water accuracy are separate verification work.
