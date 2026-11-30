"""Verify a rebuild, add a thumbnail when available, and hash generated files.

FreeCAD itself must generate GuiDocument.xml. This script preserves it unchanged.
"""
import hashlib
import io
import json
import os
from pathlib import Path
import zipfile

ROOT = Path(os.environ.get('BOATSPEED_CASE_OUTPUT', str(
    Path(__file__).resolve().parents[2] / 'output/main-enclosure-v2-rebuild')))
geometry = json.loads((ROOT / 'validation.json').read_text())
gui = json.loads((ROOT / 'gui-validation.json').read_text())
assert geometry['passed'] and geometry['print_meshes_validated']
assert gui['passed'] and not gui['embedded_file_read_error']
assert json.loads((ROOT / 'button-fit-test.json').read_text())['closed_mesh']
cad = ROOT / 'BoatSpeed_Main_Enclosure_v2.FCStd'
with zipfile.ZipFile(cad) as archive:
    assert archive.testzip() is None
    entries = {name: archive.read(name) for name in archive.namelist()}
assert b'<Camera ' in entries['GuiDocument.xml']
native_gui_hash = hashlib.sha256(entries['GuiDocument.xml']).hexdigest()
if (ROOT / 'preview.png').is_file():
    from PIL import Image
    picture = Image.open(ROOT / 'preview.png')
    picture.thumbnail((512, 512))
    buffer = io.BytesIO()
    picture.save(buffer, format='PNG')
    entries['thumbnails/Thumbnail.png'] = buffer.getvalue()
    with zipfile.ZipFile(cad, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
        for name, data in entries.items():
            archive.writestr(name, data)
with zipfile.ZipFile(cad) as archive:
    assert archive.testzip() is None
    assert hashlib.sha256(archive.read('GuiDocument.xml')).hexdigest() == native_gui_hash
parts = json.loads((ROOT / 'print-parts.json').read_text())
parts['optional_fit_test'] = {'stl': 'OPTIONAL_ButtonHoleFitTest.stl', 'quantity': 1,
                             'part_of_assembly': False}
(ROOT / 'print-parts.json').write_text(json.dumps(parts, indent=2))
files = [p for p in ROOT.iterdir() if p.is_file() and p.suffix.lower() in
         {'.fcstd', '.stl', '.step', '.json', '.svg', '.png', '.txt'} and
         p.name not in {'manifest-sha256.json', 'build-progress.txt', 'gui-progress.txt', 'gui-stack.txt'}]
manifest = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(files)}
(ROOT / 'manifest-sha256.json').write_text(json.dumps(manifest, indent=2))
print('Geometry, native file and generated-file checksums verified. Visual review remains manual.')
