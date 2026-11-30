from pathlib import Path
"""Render the actual FreeCAD tessellations with a small orthographic z-buffer.

Uses numpy and Pillow. Writes six PNG previews from the actual CAD meshes.
FreeCAD itself must create/save GUI view providers; this script never writes
GuiDocument.xml. Run the generating macro in FreeCAD for a native GUI model.
"""
import os, json, math, zipfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT=os.environ.get('BOATSPEED_CASE_OUTPUT', str(Path(__file__).resolve().parents[2] / 'output/main-enclosure-v2-rebuild'))
with open(os.path.join(ROOT,'preview-meshes.json')) as f:parts=json.load(f)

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



outer={'MainShell','RearLid','ChargeCover','DeckBracketReference','DisplayPCB','DisplayPanel','ActiveArea'}
outer|={'ButtonHead'+str(i) for i in range(4)}|{'ButtonCap'+str(i) for i in range(4)}|{'MountSpacer'+str(i) for i in range(4)}
render('preview.png',outer,camera=(1.3,2.1,1.35),size=(1450,1200),
 title='BoatSpeed V2 | main instrument enclosure',
 subtitle='Side tack buttons | top REF | POWER below display | covered USB-C | fixed 15 degree bracket',
 footer='Actual CAD geometry. 120 x 110 x 60 mm case; all switch rear depths 8 mm. Other allowances need physical checks.')
render('charging-access.png',(outer-{'ChargeCover'})|{'USBsocketIllustration','BoostModule'},camera=(2,1.4,.9),size=(1450,1200),
 title='Charging access | cover removed',
 subtitle='26 x 15 mm opening to booster USB-C | socket position is illustrative until aligned on the actual board',
 footer='The supplied cover uses a 0.8 mm silicone gasket and two screws. No bulkhead connector is assumed.')
with open(os.path.join(ROOT,'local-meshes.json')) as f:parts=json.load(f)
selection={'MainShell','Battery','D1Mini','BoostModule','FW10','DisplayPCB','DisplayClamp0','DisplayClamp1','PowerControlAllowance'}
selection|={'ButtonBody'+str(i) for i in range(4)}|{'ButtonNut'+str(i) for i in range(4)}
render('inside.png',selection,camera=(.8,-1.3,2.2),size=(1450,1200),
 title='Rear opened | internal component arrangement',
 subtitle='Silver: battery | blue: D1 mini | purple: measured booster | gold: FW10 | small pink: power-control reserve',
 footer='Lid and battery tray hidden for visibility. Electronics are reference envelopes and are NOT in the STLs.')
render('rear-lid.png',{'RearLid'},camera=(.8,-1.4,-2),size=(1450,1200),
 title='Rear lid | inside face and component supports',
 subtitle='Four blind bracket bosses | four battery-tray posts | D1 / boost shelves | horizontal FW10 cradle',
 footer='Actual printable lid, not a battery or electronics model. Print with its flat exterior on the bed.')
empty_spaces={'TFTWireTurn','TFTRightAngleWireTurn','D1WireTurn0','D1WireTurn1','BoostLeadExit','HarnessChannel','TFTChannelLink','ServiceLoopBay','TackWireTurn0','TackWireTurn1'}
connector_spaces={'TFTConnectorEnvelope','D1ConnectorEnvelope0','D1ConnectorEnvelope1','FW10CableExit'}
selection={p['name'] for p in parts if p['name'] not in {'WindowAdhesive','BatteryLeadSpace','PowerControlAllowance','USBsocketIllustration'}|empty_spaces|connector_spaces and not p['name'].startswith('ButtonWire')}
shifts={}
for p in parts:
 n=p['name'];z=0
 if n=='MainShell':z=-10
 elif n=='ClearWindow':z=-35
 elif n.startswith('ButtonHead') or n.startswith('ButtonCap'):z=-25
 elif n.startswith('DisplayClamp'):z=8
 elif n=='Battery' or n=='BatteryPadding':z=18
 elif n=='BatteryTray':z=35
 elif n in {'RearLid','D1Mini','BoostModule','FW10','ChargeGasket','ChargeCover'}:z=70
 elif n=='RearGasket':z=50
 elif n.startswith('MountSpacer'):z=90
 shifts[n]=(0,0,z)
render('exploded.png',selection,shifts,camera=(.7,-1.6,1.0),size=(1400,1700),
 title='Main enclosure | exploded assembly',
 subtitle='Printed shell, clamps, battery tray, rear lid and charging cover; electronics, glass and seals remain separate',
 footer='Use the README assembly order. Print only the seven named STL files; mount spacers require four copies.')

# At this point parts are in case-local coordinates, as used for inside.png.
selection={'MainShell','DisplayPCB','DisplayClamp0','DisplayClamp1'}
selection|={'ButtonBody'+str(i) for i in range(4)}|{'ButtonNut'+str(i) for i in range(4)}
selection|={'TFTConnectorEnvelope','D1ConnectorEnvelope0','D1ConnectorEnvelope1','FW10CableExit'}
render('wiring-space.png',selection,camera=(.8,-1.3,2.2),size=(1450,1200),
 title='Wiring space | 60 mm enclosure revision',
 subtitle='Orange: provisional plug housings | dashed cyan: EMPTY cable-slack bay and harness corridor',
 footer='Allowances are unmeasured. The orange and cyan references are NOT printed parts; test the actual plugs and harness.')
# Project outline corners with the exact same camera and fitting as render().
selected=[p for p in parts if p['name'] in selection]
n=np.array((.8,-1.3,2.2));n=n/np.linalg.norm(n)
right=np.cross([0.,0.,1.],n);right/=np.linalg.norm(right);up=np.cross(n,right)
rotation=np.array([right,up,n]);vv=np.concatenate([np.array(p['vertices']) for p in selected])
centre=(vv.max(0)+vv.min(0))/2;bounds=(vv-centre)@rotation.T
scale=min((1450-130)/np.ptp(bounds[:,0]),(1200-230)/np.ptp(bounds[:,1]))*.92
im=Image.open(os.path.join(ROOT,'wiring-space.png'));d=ImageDraw.Draw(im)
for name in ['ServiceLoopBay','HarnessChannel']:
 p=next(p for p in parts if p['name']==name);v=np.array(p['vertices']);lo=v.min(0);hi=v.max(0)
 corners=np.array([[x,y,z] for x in (lo[0],hi[0]) for y in (lo[1],hi[1]) for z in (lo[2],hi[2])])
 q=(corners-centre)@rotation.T;q=np.column_stack([725+q[:,0]*scale,130+(1200-230)/2-q[:,1]*scale])
 for i in range(8):
  for bit in (1,2,4):
   j=i^bit
   if j<i:continue
   a,b=q[i],q[j];length=np.linalg.norm(b-a)
   for k in np.arange(0,length,14):
    u=a+(b-a)*(k/length);w=a+(b-a)*(min(k+8,length)/length)
    d.line([tuple(u),tuple(w)],fill=(0,174,192),width=3)
im.save(os.path.join(ROOT,'wiring-space.png'))
