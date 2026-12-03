#!/usr/bin/env python3
"""Generate labelled manual illustrations from current display.cpp, without hardware.
Requires g++ and Pillow, plus TFT_eSPI installed by a PlatformIO build.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'docs/images')
    args = parser.parse_args()
    destination = args.output.resolve()
    destination.mkdir(parents=True, exist_ok=True)
    adapter = ROOT / 'tools/manual_renderer'
    library = ROOT / '.pio/libdeps/d1_mini/TFT_eSPI'
    if not (library / 'Fonts/Font16.c').exists():
        raise SystemExit('Build the d1_mini PlatformIO environment first to install TFT_eSPI.')
    with tempfile.TemporaryDirectory(prefix='boatspeed-manual-') as directory:
        temporary = Path(directory)
        executable = temporary / 'render'
        subprocess.run(['g++', '-std=c++17', '-O2', '-I' + str(adapter), '-I' + str(ROOT),
                        '-I' + str(ROOT / 'include'), '-I' + str(library),
                        str(adapter / 'render.cpp'), '-o', str(executable)], check=True)
        subprocess.run([str(executable), str(temporary)], check=True)
        images = []
        for source in sorted(temporary.glob('*.ppm')):
            with Image.open(source) as image:
                assert image.size == (480, 320)
                image.save(destination / (source.stem + '.png'))
            images.append(source.stem + '.png')
    # Two startup states side by side, for the manual's printed setup page.
    pair = Image.new('RGB', (980, 320), '#e2e8ec')
    for index, name in enumerate(['screen-select-tack.png', 'screen-save-reference.png']):
        with Image.open(destination / name) as image:
            pair.paste(image, (index * 500, 0))
    pair.save(destination / 'screen-setup-pair.png')
    tracked = ['src/main.cpp', 'src/display.cpp', 'src/gps.cpp', 'include/display.h',
               'include/gps.h', 'platformio.ini']
    manifest = {
        'kind': 'Software-rendered illustrations; sample data; not photographs or device captures',
        'renderer': 'Current display.cpp with a software drawing adapter and installed TFT_eSPI font data',
        'limitations': 'Adapter primitives approximate native TFT rasterization; physical brightness and reflections are not simulated',
        'resolution': [480, 320], 'images': images,
        'source_sha256': {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in tracked}
    }
    (destination / 'screen-manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print('Wrote', len(images), 'screen illustrations, a setup pair, and source manifest to', destination)

if __name__ == '__main__':
    main()
