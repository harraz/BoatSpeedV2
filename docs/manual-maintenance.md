# Maintaining the manual and screen illustrations

Reviewed December 2, 2026. The canonical manual text is [user-manual.md](user-manual.md). Its explicit page-break comments also organize the printable PDF.

## Regenerate the screen illustrations

After a PlatformIO build installs TFT_eSPI, run from the repository root:

```bash
python3 tools/render_manual_screens.py
```

Requirements: g++ with C++17 support and Python with Pillow. The script compiles `tools/manual_renderer/render.cpp` against the actual `src/display.cpp`, uses sample `DisplayState` values, and writes PNGs to `docs/images/`. Temporary compiler outputs are removed automatically.

The adapter's Arduino/TFT headers are used only by this host illustration tool, not by PlatformIO firmware. The real dependency's font data supplies the font bitmaps. Software primitives approximate the device driver's rasterization; these images are not device captures and do not simulate brightness, reflections, electrical faults, GPS reception, or physical buttons.

Sample scenes cover lifted, steady, pending, NGZ/header, missing compass, tack selection, saving a reference, and NGZ before an estimate exists. Captions must state that they use sample data. `screen-manifest.json` records the production source hashes used; regenerate after changing any listed source rather than silently keeping stale pictures.

## Rebuild the printable PDF

Use a Python environment with ReportLab installed:

```bash
python3 tools/build_user_manual_pdf.py
```

It reads the same Markdown and PNGs, writing `output/pdf/BoatSpeed-v2-user-manual.pdf`. A separate dependency file, `tools/manual-requirements.txt`, lists Pillow and ReportLab; these are documentation tools, not firmware libraries. A virtual environment is a suitable way to install them.

Example verification, using Poppler tools if installed:

```bash
pdfinfo output/pdf/BoatSpeed-v2-user-manual.pdf
pdftoppm -scale-to 1200 -png output/pdf/BoatSpeed-v2-user-manual.pdf /tmp/boatspeed-manual-page
```

Inspect every rendered page for clipped text, overlapping figures, missing images, and unhelpful page breaks. Check buttons and displayed strings against `src/main.cpp` and `src/display.cpp`. Host illustrations do not replace an actual-device check.

## Review scope

The repository index links the operating manual, current setup/wiring, NGZ model, preserved early compass tutorial, and enclosure instructions. Keep the historical compass-only listing explicitly scoped; do not present it as a replacement for the current integrated firmware. The enclosure's four-button concept and the firmware's three-button control scheme must remain distinct until power switching is implemented.

Run the documentation checks after regenerating the figures and PDF:

```bash
python3 tools/check_documentation.py
```

This verifies local Markdown targets, image sizes, and source hashes. It does not attempt to validate live external sites or the physical device.

Review all tracked project Markdown after changing behavior. Do not edit vendored `.pio` library documentation as project documentation, or infer a new hardware test result from a successful build.
