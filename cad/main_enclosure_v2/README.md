# Main enclosure revision 2: Python source

This is the Python code used to generate BoatSpeedV2's **120 × 110 × 60 mm**
instrument enclosure, including the Dupont connector and wiring-space allowances.
The geometry in `build_enclosure.py` is the delivered revision 2 macro, with
project-relative paths and a separate default rebuild destination.

The existing FreeCAD file, printable files and previews are in
`output/main-enclosure-v2/`. The original `.FCMacro` there is also Python;
FreeCAD uses that extension for a runnable macro.

## Files

| File | Purpose |
| --- | --- |
| `build_enclosure.py` | Creates the enclosure, component references, connector allowances, STL/STEP exports and geometry checks. |
| `build_button_fit_test.py` | Creates the optional strip for testing button-hole fit. |
| `finish_freecad.py` | Adds genuine FreeCAD GUI view settings to the generated native file. |
| `check_freecad.py` | Reopens that file in a fresh FreeCAD process and checks the solids and view settings. |
| `export_support.py` | Writes assembly notes, component metadata and silicone/window cutting templates. |
| `make_previews.py` | Renders six images from the generated CAD meshes, including the wiring-space view. |
| `finalize_outputs.py` | Checks the results, adds a preview thumbnail when available and writes file checksums. |
| `rebuild.py` | Runs these steps in order. |
| `assets/` | Assembly notes and component measurements/assumptions used by the export step. |

## Requirements

Geometry and native-file checks need a Python runtime that can import both
`FreeCAD` and `FreeCADGui`. Ordinary Python and PlatformIO's Python do not
automatically include those modules. This revision was built and checked with
**FreeCAD 1.1.4 on Linux**.

PNG previews also need **NumPy and Pillow** in the ordinary Python environment
running `rebuild.py`. The preview code was checked with NumPy 1.24.2 and
Pillow 9.4.0. These are CAD tools, separate from the embedded firmware libraries.
`requirements.txt` lists those two dependencies for a Python environment of your
choice. `--skip-previews` skips them and the slower image rendering.

For a bundled FreeCAD runtime, pass its `usr/bin/python` executable. The launcher
detects a sibling `usr/lib/FreeCAD.so` and sets the bundled library paths.
Alternatively pass `--runtime-root /path/to/freecad/usr` explicitly.

In FreeCAD's Python console, `import sys; print(sys.prefix)` can help locate its
runtime. Check that the selected executable exists and can import the modules.
AppImage mount paths can change: no temporary mount path is saved in this code.

## Rebuild

From the BoatSpeedV2 repository root, using the actual FreeCAD Python path:

```bash
python3 cad/main_enclosure_v2/rebuild.py \
  --freecad-python /path/to/freecad/usr/bin/python
```

The default output directory is `output/main-enclosure-v2-rebuild/`.
The launcher refuses to overwrite a nonempty directory. Choose another directory
for another run, for example:

```bash
python3 cad/main_enclosure_v2/rebuild.py \
  --freecad-python /path/to/freecad/usr/bin/python \
  --output /tmp/boatspeed-enclosure-check \
  --skip-previews
```

`FREECAD_PYTHON` can supply the interpreter instead of `--freecad-python`.
The existing bracket STEP is read from `output/deck-mount-v1/DeckBracket.step`;
`--bracket` overrides that path. No temporary working scripts are required.

Individual scripts use `BOATSPEED_CASE_OUTPUT` to select their output directory.
The geometry script also accepts `BOATSPEED_BRACKET_STEP`. The launcher sets
both variables for its child processes.

Open `BoatSpeed_Main_Enclosure_v2.FCStd` in the rebuilt directory to review the
result. Geometry and native GUI checks must pass before the launcher finishes.
If previews were requested, inspect all six PNGs yourself before printing.
The launcher does not invent a successful visual or physical inspection report.

## Editing the design

Start with the `P` dictionary near the top of `build_enclosure.py`. Dimensions
are millimetres. Some layout coordinates also appear directly in the construction
code; changing one `P` value does **not** automatically resize every related part.
Check the relevant construction and rebuild into a new output directory.

The main sections create the front shell, rear lid/carrier, battery tray, display
clamps, charging cover, component references, wiring allowances, checks and exports.
The comments explain why the rear component stack is shifted relative to its
original 52 mm construction coordinates.

Only actual printed parts enter the STL exports. Battery, electronics, clear
window, gaskets, connector envelopes and reserved wiring bays remain separate
reference objects. Print quantities and assembly instructions are exported with
the model.

Connector sizes and locations are still provisional. The checks test modeled
clearances and sampled rigid carrier movement; they do not test real cable motion,
finger access, waterproofing, on-water loads or actual fit. Confirm the TFT/D1
headers and your mixed Dupont plugs before committing to a final print.

## Firmware integration review - December 2, 2026

The documented rebuild paths, 120 x 110 x 60 mm case dimensions, script names,
and provisional component/connector allowances were checked against the current
source and assets. No geometry was changed during this documentation review.

The model's four controls include a POWER switch. The current D1 mini firmware
handles only Port, Starboard and Ref; a modeled POWER control does not establish
an implemented power-latch circuit. The [user manual](../../docs/user-manual.md)
describes the actual three-button behavior, including Ref hold-to-change-view.
Consult the [wiring guide](../../docs/gps-connection.md) for the current A0/D6
allocation before moving the electronics into the modeled carrier. The fit,
waterproofing and electrical-integration qualifications above still apply.
