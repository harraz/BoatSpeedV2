"""Copy assembly notes/metadata and regenerate the cutting templates."""
import json,os,shutil
from pathlib import Path
HERE=Path(__file__).resolve().parent
root=Path(os.environ.get('BOATSPEED_CASE_OUTPUT', str(HERE.parents[1] / 'output/main-enclosure-v2-rebuild')))
root.mkdir(parents=True,exist_ok=True)
shutil.copy2(HERE/'assets/assembly_notes.txt',root/'README.txt')
shutil.copy2(HERE/'assets/components.json',root/'components.json')
paths=json.loads((root/'rear-seal-paths.json').read_text())
svglines=[]
for path in paths:
 d='M '+' L '.join('%.3f,%.3f'%(x+10,135-y) for x,y in path)+' Z'
 svglines.append('<path class="cut" d="'+d+'"/>')
svg='''<svg xmlns="http://www.w3.org/2000/svg" width="297mm" height="210mm" viewBox="0 0 297 210">
<style>text{font:3px sans-serif;fill:#18313e}.cut{fill:none;stroke:#111;stroke-width:.15}</style>
<text x="10" y="8">BoatSpeed V2 main enclosure - cutting templates - print at 100%, no page scaling</text>
<text x="10" y="18">Rear gasket: 0.8 mm solid silicone, including screw-sealing pads</text>
REAR_PATHS
<text x="150" y="18">Clear window: 106 x 71 x 1.5 mm, R2</text>
<rect class="cut" x="150" y="25" width="106" height="71" rx="2"/>
<text x="150" y="110">Charging gasket: 0.8 mm solid silicone</text>
<rect class="cut" x="150" y="117" width="31" height="20" rx="3"/>
<rect class="cut" x="152" y="119" width="27" height="16" rx="1"/>
<text x="10" y="150">Cut black outlines. The rear gasket includes its connected pads and screw holes.</text>
<text x="10" y="157">The window is separate clear sheet; the gaskets are separate silicone sheet. Do not FDM-print these.</text>
<path d="M150 174h50 M150 171v6 M200 171v6" stroke="#111" fill="none" stroke-width=".3"/>
<text x="163" y="169">50 mm check</text>
<text x="10" y="190">Verify physical fit and gasket compression before water testing the empty enclosure.</text>
</svg>'''
(root/'cutting-templates.svg').write_text(svg.replace('REAR_PATHS','\n'.join(svglines)))

print('Assembly notes, component metadata and cutting templates exported.')
