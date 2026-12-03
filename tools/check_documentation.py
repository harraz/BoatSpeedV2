#!/usr/bin/env python3
"""Check project Markdown local links, manual illustrations, and source hashes."""
import hashlib
import json
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[1]
errors=[]
markdown=[p for p in ROOT.rglob('*.md') if '.pio' not in p.parts and '.git' not in p.parts]
for source in markdown:
    for target in re.findall(r'!?\[[^\]]*\]\(([^)]+)\)',source.read_text()):
        target=target.strip().strip('<>')
        if target.startswith(('http:','https:','mailto:','#')): continue
        path=target.split('#')[0]
        if path and not (source.parent/path).exists():errors.append(f'{source.relative_to(ROOT)}: missing {path}')
manifest=json.loads((ROOT/'docs/images/screen-manifest.json').read_text())
for name,digest in manifest['source_sha256'].items():
    if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=digest:
        errors.append(f'Screen illustrations stale after change to {name}; regenerate them')
from PIL import Image
for name in manifest['images']:
    with Image.open(ROOT/'docs/images'/name) as im:
        if im.size!=(480,320):errors.append(f'Wrong screen size: {name}')
if errors:raise SystemExit('\n'.join(errors))
print(f'Checked {len(markdown)} Markdown files, local links, {len(manifest["images"])} screens, and {len(manifest["source_sha256"])} source hashes.')
