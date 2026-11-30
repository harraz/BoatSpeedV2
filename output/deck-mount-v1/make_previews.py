from pathlib import Path
"""Render the actual FreeCAD tessellations with a small orthographic z-buffer.

Uses numpy and Pillow. Updates only the embedded thumbnail.
FreeCAD itself must create/save GUI view providers; this script never writes
GuiDocument.xml. Run the generating macro in FreeCAD for a native GUI model.
"""
import os, json, math, zipfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT=str(Path(__file__).resolve().parent)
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


all_names={p['name'] for p in parts}
render('preview.png',all_names,camera=(1.25,2.1,1.3),size=(1450,1200),
 title='BoatSpeed V2 | deck bracket - first fit model',
 subtitle='Fixed 15 degree tilt | two line passages | blue enclosure is a size allowance',
 footer='One printed bracket. Base 130 x 82 mm. Boat fit and final case attachment not yet verified.')
render('bracket-only.png',{'DeckBracket'},camera=(1.25,2.1,1.3),size=(1450,1200),
 title='Print this part | reinforced deck bracket',
 subtitle='36 x 29 mm rounded line windows | central and outer reinforcing ribs',
 footer='DeckBracket.stl only. Flat base on bed; check supports beneath window roofs and small slots.')
render('rear.png',{'DeckBracket'},camera=(1.15,-1.8,1.1),size=(1450,1200),
 title='Mast side | reinforcing ribs',
 subtitle='One central rib and two outer ribs join the upright to the base',
 footer='Single solid. The open spaces between ribs preserve both fore/aft line passages.')
render('side.png',{'DeckBracket','EnclosureAllowance'},camera=(1,0,0.02),size=(1450,1200),
 title='Side view | fixed 15 degrees from vertical',
 subtitle='Mast / bow to the left | sailor / aft to the right',
 footer='Blue: provisional 120 x 100 x 40 enclosure allowance. No fitted main enclosure exists yet.')
