"""Render the actual FreeCAD tessellations with a small orthographic z-buffer.

Uses numpy and Pillow. Updates only the embedded thumbnail.
FreeCAD itself must create/save GUI view providers; this script never writes
GuiDocument.xml. Run the generating macro in FreeCAD for a native GUI model.
"""
import os, json, math, zipfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT=os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(ROOT,'preview-meshes.json')) as f:parts=json.load(f)
with open(os.path.join(ROOT,'display-metadata.json')) as f:metadata=json.load(f)
fontpath='/usr/share/fonts/truetype/dejavu/'
def font(size,bold=False):
    try:return ImageFont.truetype(fontpath+('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf'),size)
    except OSError:return ImageFont.load_default()
BG=(242,245,247)

def render(filename, selection, shifts=None, camera=(1,-1.5,1.8), size=(1500,1100), title='',subtitle='',footer=''):
    selected=[p for p in parts if p['name'] in selection]
    shifts=shifts or {}
    n=np.array(camera,dtype=float);n/=np.linalg.norm(n)
    right=np.cross([0.,0.,1.],n);right/=np.linalg.norm(right)
    up=np.cross(n,right)
    rotation=np.array([right,up,n])
    all_v=[]
    for p in selected:all_v.append(np.array(p['vertices'])+np.array(shifts.get(p['name'],(0,0,0))))
    vv=np.concatenate(all_v); centre=(vv.max(0)+vv.min(0))/2
    projections=[(v-centre)@rotation.T for v in all_v]
    bounds=np.concatenate(projections)
    width,height=size
    free_w=width-130;free_h=height-230
    scale=min(free_w/np.ptp(bounds[:,0]),free_h/np.ptp(bounds[:,1]))*.92
    image=np.empty((height,width,3),dtype=np.uint8);image[:]=BG
    zbuffer=np.full((height,width),-np.inf)
    midx=width/2;midy=130+free_h/2
    light=np.array([-.35,-.6,1.]);light/=np.linalg.norm(light)
    for p,world,proj in zip(selected,all_v,projections):
        screen=np.column_stack([midx+proj[:,0]*scale,midy-proj[:,1]*scale,proj[:,2]])
        for face in p['faces']:
            ids=np.array(face); tri=screen[ids];points=world[ids]
            normal=np.cross(points[1]-points[0],points[2]-points[0]);length=np.linalg.norm(normal)
            if length<1e-9:continue
            normal/=length
            # Both-sided shading also handles orientation of interior cut surfaces.
            brightness=.45+.55*abs(float(np.dot(normal,light)))
            colour=np.clip(np.array(p['colour'])*255*brightness,0,255).astype(np.uint8)
            x0=max(0,int(math.floor(tri[:,0].min())));x1=min(width-1,int(math.ceil(tri[:,0].max())))
            y0=max(0,int(math.floor(tri[:,1].min())));y1=min(height-1,int(math.ceil(tri[:,1].max())))
            if x1<x0 or y1<y0:continue
            xa,ya,za=tri[0];xb,yb,zb=tri[1];xc,yc,zc=tri[2]
            denom=(yb-yc)*(xa-xc)+(xc-xb)*(ya-yc)
            if abs(denom)<1e-8:continue
            xx,yy=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5)
            aa=((yb-yc)*(xx-xc)+(xc-xb)*(yy-yc))/denom
            bb=((yc-ya)*(xx-xc)+(xa-xc)*(yy-yc))/denom
            cc=1-aa-bb;zz=aa*za+bb*zb+cc*zc
            z=zbuffer[y0:y1+1,x0:x1+1]
            mask=(aa>=-1e-7)&(bb>=-1e-7)&(cc>=-1e-7)&(zz>z)
            image[y0:y1+1,x0:x1+1][mask]=colour;z[mask]=zz[mask]
    result=Image.fromarray(image);d=ImageDraw.Draw(result)
    d.text((60,35),title,font=font(32,True),fill=(24,45,60))
    d.text((60,81),subtitle,font=font(20),fill=(68,87,99))
    d.line((60,height-86,width-60,height-86),fill=(195,207,214),width=2)
    d.text((60,height-65),footer,font=font(18),fill=(68,87,99))
    result.save(os.path.join(ROOT,filename))
    return result

outer={'MainShell','FrontBezel','RearLid','FrontMembrane'}|{'FrontScrew'+str(i) for i in range(6)}
hero=render('assembled.png',outer,title='BoatSpeed | three-button vest remote',
  subtitle='Actual CAD geometry - assembled front view',
  footer='80 x 60 x 22.4 mm case | 26.7 mm including rear strap bridge | fit prototype v1')

inside={'RearLid','RearGasket','C3Board','C3USB','C3Chip','C3Antenna','Battery','PowerBay','BatteryPlug'}
render('inside.png',inside,camera=(.7,-1.1,2.8),title='Rear lid removed | electronics layout',
  subtitle='Silver: 500 mAh battery | Blue: C3 SuperMini | Purple: reserved power-circuit space',
  footer='Supports belong to the rear lid. Actual board/pack fit and charger/regulator selection remain to be verified.')
render('rear.png',{'RearLid'},camera=(1,1,-1.5),title='Rear attachment | 20 mm webbing bridge',
  subtitle='Integral strap bridge on the outside of the removable rear lid',
  footer='21 mm clear width x 2.5 mm clear height | mounting concept, not load-tested safety equipment')

shifts={}
selection={p['name'] for p in parts if p['printed'] or p['reference']}
for p in parts:
    name=p['name'];shift=0
    if name=='RearLid' or name in inside-{'RearGasket'}:shift=-20
    elif name=='RearGasket':shift=-12
    elif name=='MainShell':shift=8
    elif name in ('CarrierTray','ButtonPCB') or name.startswith('TactileSwitch'):shift=42
    elif name.startswith('Paddle'):shift=60
    elif name=='FrontMembrane':shift=75
    elif name=='FrontBezel':shift=90
    shifts[name]=(0,0,shift)
render('exploded.png',selection,shifts,camera=(.7,-1.5,1.2),size=(1400,1700),
  title='Assembly | exploded view',
  subtitle='Top to bottom: frame, silicone, paddles, switches/carrier, shell, rear seal, electronics/lid',
  footer='Silicone and electronic components are reference parts. Print only the seven solid enclosure parts.')

# A 1:1 cutting template, with dimensions in millimetres.
svg='''<svg xmlns="http://www.w3.org/2000/svg" width="150mm" height="125mm" viewBox="0 0 150 125">
<style>text{font-family:sans-serif;font-size:3px;fill:#173346} .cut{fill:none;stroke:#111;stroke-width:.15}</style>
<text x="5" y="7">BoatSpeed vest remote v1 - silicone cutting template - print at 100%</text>
<text x="5" y="16">FRONT: 58 x 20 mm, R2; solid 0.8 mm sheet; NO button/screw holes</text>
<rect class="cut" x="5" y="20" width="58" height="20" rx="2"/>
<text x="5" y="49">REAR: one-piece perimeter with 4 screw-sealing pads; solid 0.8 mm sheet</text>
REAR_CUT_PATHS
<path d="M93 98h50 M93 96v4 M143 96v4" fill="none" stroke="#111" stroke-width=".3"/>
<text x="105" y="94">50 mm check</text>
<text x="77" y="23">Cut solid sheet, not foam.</text>
<text x="77" y="29">Black outlines are cut lines.</text>
<text x="77" y="35">Verify dimensions before cutting.</text>
<text x="93" y="61">Installed perimeter:</text>
<text x="93" y="67">0.6 mm compressed.</text>
<text x="93" y="79">Leak-test empty case.</text>
</svg>'''
with open(os.path.join(ROOT,'rear-gasket-cut-paths.json')) as f:cutpaths=json.load(f)
svgpaths=[]
for path in cutpaths:
    points=[(x+5-.8,53+60-.8-y) for x,y in path]
    d='M '+' L '.join('%.4f,%.4f'%p for p in points)+' Z'
    svgpaths.append('<path class="cut" d="'+d+'"/>')
svg=svg.replace('REAR_CUT_PATHS','\n'.join(svgpaths))
with open(os.path.join(ROOT,'silicone-cutting-template.svg'),'w') as f:f.write(svg)

# Preserve all native GUI data exactly as FreeCAD saved it. A hand-built
# GuiDocument.xml can parse as XML and still fail FreeCAD's ordered reader.
cad=os.path.join(ROOT,'BoatSpeed_Vest_Remote_v1.FCStd')
with zipfile.ZipFile(cad) as z:entries={n:z.read(n) for n in z.namelist()}
if 'GuiDocument.xml' not in entries:
    print('No native GUI data present. Open/save the model in FreeCAD to create it.')
thumb=hero.copy();thumb.thumbnail((512,512));thumbpath=os.path.join(ROOT,'thumbnail.png');thumb.save(thumbpath)
with open(thumbpath,'rb') as f:entries['thumbnails/Thumbnail.png']=f.read()
tmp=cad+'.tmp'
with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED) as z:
    for n,data in entries.items():z.writestr(n,data)
os.replace(tmp,cad)
print('Saved actual-geometry previews and silicone-cutting-template.svg; updated FCStd thumbnail; native GUI data preserved.')
