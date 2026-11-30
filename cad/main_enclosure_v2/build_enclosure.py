"""BoatSpeed V2 main instrument enclosure, wiring-space fit prototype v2.
Run using FreeCAD Python through rebuild.py. Dimensions are mm.
This is the v2 generation code; see README.md before changing layout dimensions.
STLs contain printed material only; reference components are never exported.
"""
import os, math, json
from pathlib import Path
import FreeCAD as App
import Part, MeshPart

OUT=Path(os.environ.get('BOATSPEED_CASE_OUTPUT',str(Path(__file__).resolve().parents[2] / 'output/main-enclosure-v2-rebuild')))
OUT.mkdir(parents=True,exist_ok=True)
def stage(message):
 with (OUT/'build-progress.txt').open('a') as f:f.write(message+'\n')
stage('Starting enclosure build')
P={
 'Width':120.,'Height':110.,'ShellDepth':56.,'Wall':3.2,'FrontThickness':3.,'Radius':8.,
 'LidInnerZ':56.4,'LidOuterZ':60.,'RearStackShift':8.,'RearSealGroove':.2,'RearSealNominal':.8,
 'WindowWidth':106.,'WindowHeight':71.,'WindowX':7.,'WindowY':31.,'WindowThickness':1.5,
 'WindowSeatDepth':1.8,'WindowClearance':.2,'ApertureWidth':98.,'ApertureHeight':63.,
 'BoardWidth':94.84,'BoardHeight':59.19,'BoardThickness':1.6,'DisplayTotalThickness':6.3,
 'BoardX':12.58,'BoardY':37.,'DisplayFrontZ':2.6,
 'ButtonHoleDiameter':12.4,'ButtonY':17.,'ButtonHeadDiameterAllowance':17.5,
 'ButtonRearDepthMeasured':8.,'ButtonWireDepthAllowance':16.,'SideButtonWireAllowance':16.,
 'ButtonNutDiameterAllowance':17.,'ButtonNutThicknessAllowance':3.,
 'SlidingClearancePerSide':.3,'BatterySideClearanceMin':1.,
 'BatteryLength':97.,'BatteryWidth':33.5,'BatteryThickness':10.3,
 'BatteryX':11.5,'BatteryY':52.5,'BatteryFrontZ':33.7,'BatteryPadding':.6,
 'BatteryTrayFrontZ':44.6,'BatteryTrayThickness':1.6,
 'D1LengthAllowance':34.2,'D1WidthAllowance':25.6,'D1HeightAllowance':12.,
 'BoostLengthMeasured':26.,'BoostWidthMeasured':20.,'BoostHeightMeasured':10.7,
 'FW10LengthAllowance':20.,'FW10WidthAllowance':20.,'FW10HeightAllowance':8.3,
 'FW10ShelfAngle':-105.,'ChargeOpeningWidth':26.,'ChargeOpeningHeight':15.,
 'MountPitchX':84.,'MountPitchY':64.,'MountCentreY':52.,'MountSpacerThickness':1.5,
 'InsertBoreDiameter':5.6,'InsertBoreDepth':8.,'MountBossRadius':6.,'MountBossFrontZ':46.,
 'DupontPlugProjectionAllowance':16.,'WireTurnDepthAllowance':8.,
 'DisplayHeaderLocationVerified':False,'ServiceLoopBayWidth':60.,'ServiceLoopBayHeight':32.,'ServiceLoopBayDepth':16.,
 'TiltFromVertical':15.,
}
NAME='BoatSpeed_Main_Enclosure_v2'
if NAME in App.listDocuments():raise RuntimeError('Close the existing main enclosure document before regenerating.')
doc=App.newDocument(NAME);doc.Label='BoatSpeed V2 | 60 mm enclosure | Dupont wiring-space prototype v2'
V=App.Vector
case=doc.addObject('App::Part','Instrument');case.Label='Main instrument | installed orientation'
build=doc.addObject('App::DocumentObjectGroup','Construction');build.Label='90 Construction - hidden';case.addObject(build)
prints=doc.addObject('App::DocumentObjectGroup','PrintedParts');prints.Label='01 Printed case parts';case.addObject(prints)
refs=doc.addObject('App::DocumentObjectGroup','Components');refs.Label='02 Electronics / seals / window - NOT printed';case.addObject(refs)
notes=doc.addObject('App::FeaturePython','DesignNotes');notes.Label='00 Read me - measured sizes and fit assumptions'
notes.addProperty('App::PropertyStringList','Notes');notes.Notes=[
 'Mechanical fit prototype. Four matching 12 mm momentary panel switches; POWER needs compatible power-control circuitry.',
 'Revision 2: case depth 60 mm. Rear lid is removable electronics carrier; wire and test it outside the shell.',
 'Straight Dupont plugs assumed: 16 mm projection plus separate 8 mm wire-turn depth, NOT measured connector dimensions.',
 'TFT header assumed on left short edge in landscape; clamps relieved on both short edges. Verify actual header position.',
 '60 x 32 x 16 mm free space reserved ahead of battery for cable slack. It is NOT a printed block.',
 'Cable tie eyes on shell walls secure harness; unplug front-to-rear connections before fully separating the carrier.',
 'Display listing specifies 94.84 x 59.19 x 6.3 mm; active area 73.44 x 48.96 mm.',
 'Battery listing specifies 97 x 33.5 x 10.3 mm excluding wires/plug.',
 'Booster measured by user: 20 x 26 x 10.7 mm. Socket face alignment still needs verification.',
 'Switch rear depth measured by user: 8 mm behind panel; head, D1 headers and FW10 are allowances.',
 'Facing display: PORT on right wall, STBD on left wall, REF on top wall, POWER below display.',
 'Button holes 12.4 mm for nominal 12 mm threads. Print OPTIONAL_ButtonHoleFitTest first.',
 'Side nut envelope OD17 x 3 mm is an allowance; actual nut size and flexible wire bends require checking.',
 'Window is a separate 106 x 71 x 1.5 clear sheet bonded into the front recess.',
 'Charge access uses booster USB-C socket behind a screwed cover and 0.8 mm silicone gasket.',
 'No USB socket position is claimed verified; position booster within its bay after measuring it.',
 'Rear seal is one continuous silicone perimeter with connected screw-sealing pads.',
 'Mounts to deck bracket v1 at 84 x 64 mm centres using four 1.5 mm spacers and blind M4 insert bores.',
 'FW10 shelf is horizontal when installed on the agreed 15 degree mount; actual module size unverified.',
 'Exported STL names identify only printable parts. All electronics, battery, window and seals are separate references.',
 'MainShell STL: front down. RearLid STL: flat outside down. Read print notes for support areas.',
 'Native geometry and clearances are checked; actual fit, seal and load tests remain to be done.',
]
notes.addProperty('App::PropertyString','ParametersJSON');notes.ParametersJSON=json.dumps(P,sort_keys=True)
colors={};all_final=[];all_refs=[];printed=[]
def src(o):build.addObject(o);return o
def feature(name,shape,label=None):
 o=doc.addObject('Part::Feature',name);o.Shape=shape;o.Label=label or name;return src(o)
def box(name,x,y,z,w,h,d):
 o=doc.addObject('Part::Box',name);o.Length=w;o.Width=h;o.Height=d;o.Placement.Base=V(x,y,z);return src(o)
def cyl(name,x,y,z,r,h,direction=V(0,0,1)):
 o=doc.addObject('Part::Cylinder',name);o.Radius=r;o.Height=h
 o.Placement=App.Placement(V(x,y,z),App.Rotation(V(0,0,1),direction));return src(o)
def rr_shape(x,y,z,w,h,r,d):
 # Rounded rectangle prism, smooth corners in XY and flat parallel faces.
 shapes=[Part.makeBox(w-2*r,h,d,V(x+r,y,z)),Part.makeBox(w,h-2*r,d,V(x,y+r,z))]
 shapes += [Part.makeCylinder(r,d,V(xx,yy,z)) for xx in (x+r,x+w-r) for yy in (y+r,y+h-r)]
 return shapes[0].multiFuse(shapes[1:]).removeSplitter()
def rr(name,x,y,z,w,h,r,d):return feature(name,rr_shape(x,y,z,w,h,r,d))
def fuse(name,objects):
 if len(objects)==1:return objects[0]
 o=doc.addObject('Part::MultiFuse',name);o.Shapes=objects;o.Refine=True;return src(o)
def cut(name,base,tools):
 o=doc.addObject('Part::Cut',name);o.Base=base;o.Tool=fuse(name+'Tools',tools);o.Refine=True;return src(o)
def ring_shape(x,y,z,w,h,r,border,d):
 return rr_shape(x,y,z,w,h,r,d).cut(rr_shape(x+border,y+border,z-.1,w-2*border,h-2*border,max(.3,r-border),d+.2)).removeSplitter()
def finished(o,label,color):
 build.removeObject(o);prints.addObject(o);o.Label=label;colors[o.Name]=color;printed.append(o);all_final.append(o);return o
def reference(name,shape,label,color,visible=False):
 o=doc.addObject('Part::Feature',name);o.Shape=shape;o.Label=label;refs.addObject(o);colors[name]=color;all_refs.append(o)
 o.addProperty('App::PropertyBool','ShowInAssembly');o.ShowInAssembly=visible;return o
def text_shape(word,size,cx,y,z,depth,mirror=False):
 candidates=[('/usr/share/fonts/truetype/dejavu/','DejaVuSans.ttf'),
  (str(Path(App.getResourceDir())/'data/fonts')+os.sep,'FreeSans.ttf'),('C:/Windows/Fonts/','arial.ttf')]
 font=next(((a,b) for a,b in candidates if Path(a,b).exists()),None)
 if not font:raise RuntimeError('A font is required to regenerate engraved labels.')
 letters=Part.makeWireString(word,font[0],font[1],size)
 face=Part.makeCompound([Part.makeFace(l,'Part::FaceMakerBullseye') for l in letters]);bb=face.BoundBox
 face.translate(V(cx-(bb.XMin+bb.XMax)/2,y-bb.YMin,z))
 result=face.extrude(V(0,0,depth))
 if mirror:
  result=result.mirror(V(cx,0,0),V(1,0,0))
 return result

W,H,D=P['Width'],P['Height'],P['ShellDepth'];wall=P['Wall']
rear_xy=[(7,7),(60,7),(113,7),(14,103),(60,103),(106,103)]
mount_xy=[(18,20),(102,20),(18,84),(102,84)]
tray_xy=[(8,55),(112,55),(8,75),(112,75)]
display_xy=[(8,42),(8,92),(112,42),(112,92)]
stop_boxes=[(2.5,65,4,4),(113.5,65,4,4),(28,2.5,4,4),(88,103.5,4,4)]
# Viewed facing the display: PORT on the right wall, STBD on the left.
# All rear-depth measurements start at the INSIDE of the panel.
buttons=[
 ('PORT',V(0,93.2,21),V(1,0,0),wall,16.),
 ('STBD',V(120,93.2,21),V(-1,0,0),wall,16.),
 ('REF',V(35,110,22),V(0,-1,0),wall,16.),
 ('POWER',V(60,21,0),V(0,0,1),3.,16.),
]

# Main shell: front roof, rounded walls, display aperture and four real panel holes.
outer=rr('ShellBlank',0,0,0,W,H,P['Radius'],D)
inner=rr('MainCavity',wall,wall,P['FrontThickness'],W-2*wall,H-2*wall,P['Radius']-wall,D)
shell=cut('HollowShell',outer,[inner])
posts=[cyl('RearScrewBoss'+str(i),x,y,2.5,4.5,D-2.5) for i,(x,y) in enumerate(rear_xy)]
for i,(x,y,w,h) in enumerate(stop_boxes):posts.append(box('RearCompressionStop'+str(i),x,y,D-.2,w,h,.6))
# Display feet support PCB corners, away from the panel glass.
for i,(x,y) in enumerate(display_xy):
 posts.append(cyl('DisplayPost'+str(i),x,y,2.5,3.,6.7))
 fx=x if x<60 else x-7
 posts.append(box('DisplayCornerFoot'+str(i),fx,y-2.5,6.5,7,5,.8))
# Side hatch screws have blind holes; their bosses remain closed to the cavity.
for i,y in enumerate([25.,59.]):
 posts.append(cyl('HatchScrewBoss'+str(i),111,y,41.,3.,9.,V(1,0,0)))
 posts.append(cyl('HatchStop'+str(i),119.8,y,41.,1.8,.6,V(1,0,0)))
# Cable-tie eyes: open accessible slots, joined to the shell walls, away from seal lands.
tie_tools=[]
for i,y in enumerate([28.,74.]):
 for side,x in [('Left',3.),('Right',112.)]:
  posts.append(box('TieEye'+side+str(i),x,y-3,16,5,6,8))
  tie_tools.append(box('TieSlot'+side+str(i),x+1.5,y-3.2,18.5,2,6.4,3))
for i,x in enumerate([30.,90.]):
 posts.append(box('LowerTieEye'+str(i),x-3,3.,16,6,5,8))
 tie_tools.append(box('LowerTieSlot'+str(i),x-3.2,4.5,18.5,6.4,2,3))
shell=fuse('ShellWithPosts',[shell]+posts)
tools=tie_tools+[rr('DisplayAperture',11,35,-.2,98,63,2,4),
 rr('WindowSeat',6.8,30.8,-.1,106.4,71.4,2.2,1.9)]
for i,(name,p,axis,t,wire_depth) in enumerate(buttons):
 q=p-axis*.2
 tools.append(cyl('ButtonBore'+str(i),q.x,q.y,q.z,P['ButtonHoleDiameter']/2,t+.4,axis))
tools.append(feature('PowerLegend',text_shape('POWER',2.8,60,4.,-.05,.5,mirror=True)))
tools.append(feature('RefLegend',text_shape('REF',2.8,35,104.,-.05,.5,mirror=True)))
for i,(x,y) in enumerate(rear_xy):tools.append(cyl('RearBlindPilot'+str(i),x,y,D-12,1.25,13))
for i,(x,y) in enumerate(display_xy):tools.append(cyl('DisplayPilot'+str(i),x,y,4.2,.85,5.3))
# Right-side aperture. Local rectangle axes become +Y and +Z; extrusion is +X.
mat=App.Matrix();mat.A11=0;mat.A12=0;mat.A13=1;mat.A21=1;mat.A22=0;mat.A23=0;mat.A31=0;mat.A32=1;mat.A33=0
side_rot=App.Rotation(mat)
def side_shape(shape,x):shape.Placement=App.Placement(V(x,0,0),side_rot);return shape
tools.append(feature('PortLegend',side_shape(text_shape('PORT',2.6,93.2,4.5,0,.5,mirror=True),-.05)))
tools.append(feature('StarboardLegend',side_shape(text_shape('STBD',2.6,93.2,4.5,0,.5),119.55)))
tools.append(feature('ChargeOpening',side_shape(rr_shape(29,35,0,26,15,2,12),110)))
charge_ring2d=ring_shape(26.5,32.5,0,31,20,3,2,.22)
tools.append(feature('ChargeSealRecess',side_shape(charge_ring2d,119.8)))
for i,y in enumerate([25.,59.]):tools.append(cyl('ChargeBlindPilot'+str(i),113,y,41.,1.05,8,V(1,0,0)))
shell=finished(cut('MainShell',shell,tools),'A Main shell | window / 4 switches / charging hatch',(.20,.32,.40))
stage('Main shell constructed')

# One-piece rear gasket: perimeter plus connected sealing pads at all six screws.
gasket_outline=ring_shape(.8,.8,0,118.4,108.4,7.2,1.8,.6)
gs=[gasket_outline]
for x,y in rear_xy:
 gs.append(Part.makeCylinder(3.8,.6,V(x,y,0)))
 by=1.7 if y<55 else 106.2
 gs.append(Part.makeBox(2.,2.1,.6,V(x-1,by,0)))
gasket_shape=gs[0].multiFuse(gs[1:])
gasket_shape=gasket_shape.cut(Part.makeCompound([Part.makeCylinder(1.9,1,V(x,y,-.2)) for x,y in rear_xy])).removeSplitter()
assert len(gasket_shape.Solids)==1,'Rear gasket must be connected'
gasket_installed=gasket_shape.copy();gasket_installed.translate(V(0,0,48))
reference('RearGasket',gasket_installed,'CUT SILICONE | 0.8 mm sheet, compressed to 0.6',(.23,.72,.48))

# Rear lid is printed flat exterior down. All component supports are inside.
lid=rr('LidBlank',0,0,48.4,W,H,8,3.6)
lip=feature('LocatingLip',ring_shape(3.5,3.5,47.0,113,103,4.5,1.,1.5))
lip_tools=[cyl('LipBossRelief'+str(i),x,y,46.8,4.9,2) for i,(x,y) in enumerate(rear_xy)]
lip_tools += [box('LipStopRelief'+str(i),x-.3,y-.3,46.8,w+.6,h+.6,2) for i,(x,y,w,h) in enumerate(stop_boxes)]
lip=cut('RelievedLocatingLip',lip,lip_tools)
lid_parts=[lid,lip]
for i,(x,y) in enumerate(mount_xy):lid_parts.append(cyl('BlindMountBoss'+str(i),x,y,38,6,10.5))
for i,(x,y) in enumerate(tray_xy):lid_parts.append(cyl('BatteryTrayPost'+str(i),x,y,38.2,3,10.3))
# Tie-down shelves for the MCU and boost module: small supports, not battery blocks.
for name,x,y,w,h,z in [('D1',25.,10.5,38.2,29.6,44.6),('Boost',75.5,28.,41.,27.,44.5)]:
 shelf=rr(name+'Shelf',x,y,z,w,h,1.5,1.2)
 shelf=cut(name+'ShelfReliefs',shelf,[cyl(name+'Relief'+str(i),mx,my,z-.1,6.5,1.5) for i,(mx,my) in enumerate(mount_xy)]+[
  cyl(name+'BodyRelief'+str(i),mx,my,z-.1,4.9,1.5) for i,(mx,my) in enumerate(rear_xy)])
 lid_parts.append(shelf)
 for j,(px,py) in enumerate([(x+5,y+5),(x+w-5,y+h-5)]):lid_parts.append(cyl(name+'Foot'+str(j),px,py,z+1.,2.2,48.5-z-1.))
 # End stops and tie slots; retain board with removable ties/foam, not guessed holes.
 lid_parts.append(box(name+'Guide',x,y+2,z-2,1.2,h-4,3.3))

# FW10 cradle: its patch antenna and compass board are horizontal on the mount.
gps_rot=App.Rotation(V(1,0,0),P['FW10ShelfAngle'])
gps_origin=V(80,95.5,45)
gps_normal=gps_rot.multVec(V(0,0,1))
shelf_shape=Part.makeBox(26,22,1.2,V(-3,-1,-1.8))
for sx in [-2.5,21.]:shelf_shape=shelf_shape.cut(Part.makeBox(1.5,4,2,V(sx,8,-2)))
shelf_shape.Placement=App.Placement(gps_origin,gps_rot)
lid_parts.append(feature('GPSShelf',shelf_shape))
# Two tapered arms connect the tilted shelf to the rear lid without blocking it.
for i,x in enumerate([79.,100.]):
 pts=[V(x,93.3,47.9),V(x,94.3,47.9),V(x,95.5,45.5),V(x,94.5,45.5),V(x,93.3,47.9)]
 arm=Part.Face(Part.Wire(Part.makePolygon(pts).Edges)).extrude(V(1.0,0,.6))
 lid_parts.append(feature('GPSArm'+str(i),arm))
 # Extra rear-lid landing pads bridge to the arm roots.
 lid_parts.append(box('GPSRoot'+str(i),x,93.,47.7,1.,2.,.8))
lid=fuse('LidWithInternalMounts',lid_parts)
# OCC's optional face-refinement creates a bad seam at these intersecting
# support lands. Keep the valid unrefined native union and cut instead.
lid.Refine=False
lid_tools=[]
# Seal groove follows the actual connected gasket, cut into lid underside.
groove=gasket_shape.copy();groove.translate(V(0,0,48.4))
# Original outline thickness .6; intersect only the first .2 mm of the lid.
groove=groove.common(Part.makeBox(122,112,.2,V(-1,-1,48.4)))
lid_tools.append(feature('RearSealRecess',groove))
for i,(x,y) in enumerate(rear_xy):
 lid_tools.append(cyl('LidScrewHole'+str(i),x,y,48.2,1.7,4.2))
 # Flush M3 countersunk heads must not foul the bracket behind the lid.
 lid_tools.append(feature('RearCountersink'+str(i),Part.makeCone(1.7,3.5,1.8,V(x,y,50.4))))
for i,(x,y) in enumerate(mount_xy):lid_tools.append(cyl('M4InsertBore'+str(i),x,y,44,2.8,8.2))
for i,(x,y) in enumerate(tray_xy):lid_tools.append(cyl('TrayBlindPilot'+str(i),x,y,38.0,1.05,6.2))
for name,x,y,w,h,z in [('D1',25.,10.5,38.2,29.6,44.6),('Boost',75.5,28.,41.,27.,44.5)]:
 for j,yy in enumerate([y+.3,y+h-1.5]):lid_tools.append(box(name+'TieSlot'+str(j),x+12,yy,z-.1,12,1.2,1.5))
lid=cut('RearLid',lid,lid_tools);lid.Refine=False
lid=finished(lid,'B Rear lid | battery posts / boards / horizontal FW10 shelf',(.43,.51,.56))
stage('Rear lid constructed')

# Removable battery tray. Pack clearance is in front of this thin tray.
tray=rr('BatteryTrayBlank',5,50,36.6,110,39.5,2,1.6)
tray_parts=[tray,box('BatteryLeftGuide',9.5,51.5,31.6,1.2,35,5.2),box('BatteryRightGuide',109.3,51.5,31.6,1.2,35,5.2),
 box('BatteryLowerGuide',10,50.5,31.6,100,1.2,5.2),box('BatteryUpperGuide',10,86.8,31.6,100,1.2,5.2)]
tray=fuse('BatteryTrayWithGuides',tray_parts)
tt=[cyl('TrayScrewHole'+str(i),x,y,36.4,1.4,2.2) for i,(x,y) in enumerate(tray_xy)]
tt += [cyl('TrayMountRelief'+str(i),x,y,31,6.8,10) for i,(x,y) in enumerate(mount_xy)]
tt += [box('BatteryStrapSlot'+str(i),54,y,36.4,12,1.2,2.2) for i,y in enumerate([50.3,88.0])]
# Clearance notches let the loaded lid/tray pass the shell's compression stops.
tt += [box('TrayInsertionReliefLeft',4.8,64.5,30,2.5,5,10),box('TrayInsertionReliefRight',112.7,64.5,30,2.5,5,10)]
# Side switches/nuts occupy the upper tray corners. Keep both tray fasteners
# farther down at Y=75; these notches also provide room to bend the switch wires.
tt += [box('TackSwitchTrayReliefLeft',4,81,30,18,20,12),box('TackSwitchTrayReliefRight',98,81,30,18,20,12)]
tray=finished(cut('BatteryTray',tray,tt),'C Battery tray | thin floor, edge guides and strap slots',(.66,.71,.70))

# Two identical straps clamp the display PCB edges against the corner feet.
clamps=[]
for i,x in enumerate([5.,103.]):
 c=rr('DisplayClampBlank'+str(i),x,38,9.2,12,58,2,2)
 holes=[cyl('DisplayClampHole'+str(i)+str(j),x+3 if i==0 else x+9,y,9.0,1.1,2.5) for j,y in enumerate([42,92])]
 # Expose the centre of both short PCB edges for header pins and plug housings.
 holes.append(box('HeaderRelief'+str(i),12 if i==0 else 102,49,9.,6,32,2.5))
 c=finished(cut('DisplayClamp'+str(i),c,holes),'D'+str(i+1)+' Display PCB edge clamp',(.66,.71,.70));clamps.append(c)

# Charging cover and silicone gasket, with two captive-access screws.
cap=feature('ChargeCoverBlank',side_shape(rr_shape(22,20,0,40,27,3,3),120.4))
captools=[cyl('CapHole'+str(i),120.2,y,33.,1.4,3.5,V(1,0,0)) for i,y in enumerate([25.,59.])]
captools.append(feature('ChargeLegend',side_shape(text_shape('USB-C',3.,42,32,2.6,.6),120.4)))
cap=finished(cut('ChargeCover',cap,captools),'E Charging hatch cover | remove 2 screws for USB-C access',(.71,.76,.75))
seal_shape=side_shape(ring_shape(26.5,24.5,0,31,20,3,2,.6),119.8)
reference('ChargeGasket',seal_shape,'CUT SILICONE | charging cover seal, nominal 0.8',(.23,.72,.48))
for i,(x,y) in enumerate(mount_xy):
 sp=Part.makeCylinder(6,1.5,V(x,y,52)).cut(Part.makeCylinder(2.25,1.9,V(x,y,51.8)))
 o=doc.addObject('Part::Feature','MountSpacer'+str(i));o.Shape=sp;prints.addObject(o);o.Label='F Mount spacer '+str(i+1)+' | 1.5 mm';colors[o.Name]=(.68,.73,.73);all_final.append(o)
 if i==0:printed.append(o)

# Physical component envelopes, separate from printable geometry.
pcb_z=P['DisplayFrontZ']+P['DisplayTotalThickness']-P['BoardThickness']
reference('DisplayPCB',Part.makeBox(94.84,59.19,1.6,V(12.58,37,pcb_z)),
 'DISPLAY | verified outline, PCB thickness and corner-foot locations provisional',(.16,.40,.61),True)
reference('DisplayPanel',Part.makeBox(90,55,4.7,V(15,39.1,2.6)),
 'DISPLAY | panel outline allowance; active area from listing',(.08,.13,.17),True)
reference('ActiveArea',Part.makeBox(73.44,48.96,.1,V(23.28,42.115,2.5)),
 'DISPLAY | 73.44 x 48.96 active area, centred placement provisional',(.13,.25,.29),True)
window=reference('ClearWindow',rr_shape(7,31,0,106,71,2,1.5),'CUT CLEAR SHEET | 106 x 71 x 1.5, R2',(.72,.89,.93),True)
adhesive=ring_shape(7,31,1.5,106,71,2,4,.3)
reference('WindowAdhesive',adhesive,'SEALANT | 0.3 mm bond-line allowance under clear-window perimeter',(.25,.65,.55))
button_bodies=[]
button_nuts=[]
for i,(name,p,axis,t,wire_depth) in enumerate(buttons):
 head=reference('ButtonHead'+str(i),Part.makeCylinder(8.75,7.0,p-axis*7,axis),name+' | matching momentary switch; head size allowance',(.17,.19,.20),True)
 color=[(.84,.23,.15),(.18,.62,.37),(.27,.34,.39),(.27,.34,.39)][i]
 reference('ButtonCap'+str(i),Part.makeCylinder(5.3,2,p-axis*8.7,axis),name+' | cap reference',color,True)
 body=reference('ButtonBody'+str(i),Part.makeCylinder(6,t+8,p,axis),name+' | measured 8 mm behind panel',(.19,.23,.26))
 button_bodies.append(body)
 nut=Part.makeCylinder(8.5,3,p+axis*t,axis).cut(Part.makeCylinder(6.2,3.2,p+axis*(t-.1),axis))
 button_nuts.append(reference('ButtonNut'+str(i),nut,name+' | retaining nut allowance: OD17 x 3; verify actual nut',(.56,.59,.60)))
 reference('ButtonWireSpace'+str(i),Part.makeCylinder(3,wire_depth,p+axis*(t+8),axis),name+' | 16 mm local lead/inline-connector allowance; dimensions provisional',(.68,.43,.22))
battery=reference('Battery',Part.makeBox(97,33.5,10.3,V(11.5,52.5,25.7)),
 'BATTERY | EEMB LP103395 97 x 33.5 x 10.3; wires/plug extra',(.74,.77,.78))
reference('BatteryPadding',Part.makeBox(97,33.5,.6,V(11.5,52.5,36.0)), 'FOAM | 0.6 battery rear padding allowance',(.35,.37,.38))
reference('BatteryLeadSpace',Part.makeBox(6,12,8,V(109,56,21)), 'WIRING | battery lead/plug reserved space; route clear of pouch',(.68,.43,.22))
d1=reference('D1Mini',Part.makeBox(34.2,25.6,12,V(27.,12.5,32.6)), 'MCU | D1 mini + headers allowance, actual board unmeasured',(.14,.40,.61))
boost=reference('BoostModule',Part.makeBox(26,20,10.7,V(88.5,30.,33.8)), 'POWER | user measured 20 x 26 x 10.7; socket face +X assumed',(.49,.31,.61))
reference('USBsocketIllustration',side_shape(ring_shape(37.1,37.2,0,9.8,3.8,1.2,.5,.8),114.5),
 'USB-C | illustrative socket location; confirm alignment on measured module',(.72,.76,.77))
gps_shape=Part.makeBox(20,20,8.3);gps_shape.Placement=App.Placement(gps_origin,gps_rot)
gps=reference('FW10',gps_shape,'GPS / COMPASS | 20 x 20 x 8.3 allowance; antenna upward when installed',(.79,.71,.40))
# A reserved region for momentary-button latch circuitry; no circuit is supplied.
reference('PowerControlAllowance',Part.makeBox(22,18,8,V(74,10,20)), 'RESERVED | power-control circuitry allowance; electrical design outstanding',(.61,.36,.53))

# Rear-side layout is constructed in the original 52 mm reference coordinates;
# move that complete stack rearward by 8 mm for the new 60 mm case.
# The TFT, switch bodies, front roof and power-control reserve stay fixed.
rear_stack=[lid,tray]+[doc.getObject('MountSpacer'+str(i)) for i in range(4)]
rear_stack += [doc.getObject(n) for n in ['RearGasket','ChargeGasket','ChargeCover','Battery','BatteryPadding',
 'BatteryLeadSpace','D1Mini','BoostModule','FW10','USBsocketIllustration']]
for o in rear_stack:
 placement=o.Placement;placement.Base.z+=P['RearStackShift'];o.Placement=placement

# Connector housings and wire spaces are conservative FIT ALLOWANCES, not
# measured manufacturer models. They never enter the printable STL exports.
# Display in landscape: assume the 9-pin header lies on its left short edge.
# Both end clamps have a relief so that a header is not trapped under a clamp.
connector_refs=[];wiring_spaces=[];moving_connectors=[]
def connector(name,shape,label,moves=False):
 o=reference(name,shape,'CONNECTOR ALLOWANCE | '+label,(.85,.61,.18))
 connector_refs.append(o)
 if moves:moving_connectors.append(o)
 return o
def wire_space(name,shape,label):
 o=reference(name,shape,'EMPTY WIRING SPACE | '+label,(.30,.71,.72))
 wiring_spaces.append(o);return o
tft_plug=Part.makeBox(7,26,16,V(13.5,52,8.9)).fuse(Part.makeBox(16,26,6,V(13.5,52,11.3)))
connector('TFTConnectorEnvelope',tft_plug,'TFT short-edge row; straight 16 mm projection OR inward right-angle; header position unverified')
wire_space('TFTWireTurn',Part.makeBox(11,30,8,V(13.5,50,24.9)), 'TFT straight-plug leads: 8 mm additional bend space')
wire_space('TFTRightAngleWireTurn',Part.makeBox(8,26,6,V(29.5,52,11.3)), 'TFT inward right-angle cable exit')
for i,y in enumerate([12.5,34.6]):
 s=Part.makeBox(34.2,3.5,16,V(27,y,24.6))
 # Lateral allowance faces toward the middle of the board, never through wall.
 s=s.fuse(Part.makeBox(34.2,8,6,V(27,y+3.5 if i==0 else y-8,34.6)))
 connector('D1ConnectorEnvelope'+str(i),s,'D1 header row; straight or inward right-angle plugs',True)
 wire_space('D1WireTurn'+str(i),Part.makeBox(34.2,3.5,8,V(27,y,16.6)), 'D1 straight plug cable turns: 8 mm')
gps_exit=Part.makeBox(16,4,4.5,V(-16,2,0));gps_exit.Placement=App.Placement(gps_origin+V(0,0,P['RearStackShift']),gps_rot)
connector('FW10CableExit',gps_exit,'FW10 existing cable/socket exit; actual socket position unverified',True)
wire_space('BoostLeadExit',Part.makeBox(10.5,16,9.5,V(78,32,42)), 'booster power leads beside board; no connector type assumed')
wire_space('HarnessChannel',Part.makeBox(76,6,16,V(22,43,13)), 'main harness routing corridor below battery footprint')
wire_space('TFTChannelLink',Part.makeBox(5.5,10,8,V(19,44,24.9)), 'display wires into main harness corridor')
wire_space('ServiceLoopBay',Part.makeBox(60,32,16,V(30,52,15)), '60 x 32 x 16 free bay for cable slack ahead of battery; NOT a printed block')
for i,(name,p,axis,t,wire_depth) in enumerate(buttons[:2]):
 wire_space('TackWireTurn'+str(i),Part.makeCylinder(4,8,p+axis*(t+8+16),axis), name+' lead bend after local connector space')

doc.recompute()
# Geometry is built headlessly for fast deterministic boolean recomputes.
stage('All geometry recomputed')
# Install case relative to the existing bracket, preserving its original slots.
a=math.radians(15);sn,cs=math.sin(a),math.cos(a);n=V(0,cs,sn);u=V(0,-sn,cs)
installed=App.Placement(V(-60,56,4)+u*35+n*(P['LidOuterZ']+6.5),App.Rotation(V(1,0,0),105))
case.Placement=installed
bracket_path=Path(os.environ.get('BOATSPEED_BRACKET_STEP',str(Path(__file__).resolve().parents[2] / 'output/deck-mount-v1/DeckBracket.step')))
bracket=doc.addObject('Part::Feature','DeckBracketReference');bracket.Label='REFERENCE | existing deck bracket v1 - already supplied separately'
bracket.Shape=Part.read(str(bracket_path));colors[bracket.Name]=(.40,.48,.53)
doc.recompute()

# Meaningful geometric checks: printable connected solids, component fit,
# mating clearances, the existing bracket and line envelopes.
report={'parts':{},'component_collisions':[],'printed_collisions':[],
 'component_pair_collisions':[],
 'known_dimensions_mm':{'display':[94.84,59.19,6.3],'battery':[97,33.5,10.3],'booster_user_measurement':[20,26,10.7],'switch_rear_depth_user_measurement':8,'button_hole_nominal':12},
 'unverified':['switch head diameter/protrusion','USB socket position','D1 pin/header stack','FW10 size','boat fit','power latch circuit',
 'actual Dupont housings and header directions','TFT header location','FW10 cable socket position','real harness assembly and service-loop motion'],
 'rear_gasket_connected':len(gasket_shape.Solids)==1,'rear_gasket_installed_thickness':.6,
 'rear_gasket_nominal_thickness':.8,'mount_centres_mm':mount_xy,'parameters':P}
report['battery_to_blind_mount_boss_depth_clearance_mm']=2.0
report['wiring_assumptions']={'user_connector_types':'mixture / not sure',
 'plug_projection_allowance_mm':16,'additional_wire_turn_depth_mm':8,
 'right_angle_headers':'lateral allowance toward board interior; outward-facing plugs not guaranteed',
 'display_header':'provisional left short PCB edge in landscape',
 'service_bay_mm':[60,32,16], 'harness_motion_simulated':False,
 'assembly':'rear lid carries electronics; prewire outside shell; leave slack to lift and unplug front connections'}
report['button_layout']=[{'name':name,'outer_panel_centre_case_mm':[p.x,p.y,p.z],
 'inward_axis':[axis.x,axis.y,axis.z],'panel_thickness_mm':t,'rear_depth_mm':8,
 'wire_bend_allowance_mm':wire_depth} for name,p,axis,t,wire_depth in buttons]
report['side_button_to_battery_min_distance_mm']=[round(o.Shape.distToShape(battery.Shape)[0],4) for o in button_bodies[:2]]
for o in all_final:
 s=o.Shape;bb=s.BoundBox
 if s.isNull():
  bad=[{'name':q.Name,'type':q.TypeId,'state':list(q.State)} for q in doc.Objects if hasattr(q,'Shape') and q.Shape.isNull()]
  (OUT/'failed-geometry.json').write_text(json.dumps(bad,indent=2))
  raise RuntimeError('Null printable shape: '+o.Name)
 report['parts'][o.Name]={'valid':s.isValid(),'solids':len(s.Solids),'volume_mm3':s.Volume,'bounds_mm':[bb.XLength,bb.YLength,bb.ZLength]}
 assert s.isValid() and len(s.Solids)==1 and s.Volume>0,'Bad printable part: '+o.Name
for i,aobj in enumerate(all_final):
 for bobj in all_final[i+1:]:
  vol=aobj.Shape.common(bobj.Shape).Volume
  if vol>1e-5:report['printed_collisions'].append([aobj.Name,bobj.Name,round(vol,6)])
for obj in [battery,d1,boost,gps]+button_bodies+button_nuts:
 for part in all_final:
  vol=obj.Shape.common(part.Shape).Volume
  if vol>1e-5:report['component_collisions'].append([obj.Name,part.Name,round(vol,6)])
# PCB edge contacts are expected at the support plane, but must not consume volume.
for part in all_final:
 vol=doc.DisplayPCB.Shape.common(part.Shape).Volume
 if vol>1e-5:report['component_collisions'].append(['DisplayPCB',part.Name,round(vol,6)])
core_components=[battery,d1,boost,gps,doc.DisplayPCB,doc.PowerControlAllowance]+button_bodies+button_nuts+connector_refs
for obj in [doc.PowerControlAllowance,doc.BatteryLeadSpace]+[doc.getObject('ButtonWireSpace'+str(i)) for i in range(4)]+connector_refs+wiring_spaces:
 for part in all_final:
  vol=obj.Shape.common(part.Shape).Volume
  if vol>1e-5:report['component_collisions'].append([obj.Name,part.Name,round(vol,6)])
for obj in [doc.BatteryLeadSpace]+[doc.getObject('ButtonWireSpace'+str(i)) for i in range(4)]+wiring_spaces:
 # Wiring bays may join/overlap each other. They must clear hardware and the
 # actual power-control reserved region. Own connector contacts are intentional.
 for other in [battery,d1,boost,gps,doc.DisplayPCB,doc.PowerControlAllowance]+button_bodies+button_nuts:
  vol=obj.Shape.common(other.Shape).Volume
  if vol>1e-5:report['component_pair_collisions'].append([obj.Name,other.Name,round(vol,6)])
for i,aa in enumerate(core_components):
 for bb in core_components[i+1:]:
  vol=aa.Shape.common(bb.Shape).Volume
  if vol>1e-5:report['component_pair_collisions'].append([aa.Name,bb.Name,round(vol,6)])
inverse=installed.inverse()
bshape=bracket.Shape.copy();bshape.Placement=inverse.multiply(bshape.Placement)
report['bracket_collisions']=[]
for part in all_final:
 vol=part.Shape.common(bshape).Volume
 if vol>1e-5:report['bracket_collisions'].append([part.Name,round(vol,6)])
report['line_clearance']=[]
for x in [-33,-28,-23,23,28,33]:
 for z in [14,19,24]:
  probe=Part.makeCylinder(4,94,V(x,-6,z),V(0,1,0));probe.Placement=inverse.multiply(probe.Placement)
  hits=sum(part.Shape.common(probe).Volume for part in all_final)
  report['line_clearance'].append({'x':x,'z':z,'collision_mm3':round(hits,7)})
gps_up=installed.Rotation.multVec(gps_rot.multVec(V(0,0,1)))
report['gps_normal_world']=[gps_up.x,gps_up.y,gps_up.z]
report['loaded_lid_insertion']=[]
stationary=Part.makeCompound([shell.Shape]+[c.Shape for c in clamps]+[doc.DisplayPCB.Shape]+[c.Shape for c in button_bodies+button_nuts]+[doc.TFTConnectorEnvelope.Shape])
moving=Part.makeCompound([lid.Shape,tray.Shape,battery.Shape,d1.Shape,boost.Shape,gps.Shape]+[c.Shape for c in moving_connectors])
for dz in [40,32,24,16,12,8,4,2,0]:
 moved=moving.copy();moved.translate(V(0,0,dz))
 report['loaded_lid_insertion'].append({'rearward_offset_mm':dz,'collision_mm3':round(stationary.common(moved).Volume,7)})
 stage('Insertion check offset '+str(dz))
report['passed']=not any([report['component_collisions'],report['component_pair_collisions'],report['printed_collisions'],report['bracket_collisions'],
 any(c['collision_mm3']>1e-5 for c in report['line_clearance']),any(c['collision_mm3']>1e-5 for c in report['loaded_lid_insertion'])])
if not report['passed']:
 report['lid_source_collisions']=[]
 for aa in lid_parts:
  for bb in [shell,tray,battery,boost,d1,gps]:
   c=aa.Shape.common(bb.Shape)
   if c.Volume>1e-5:
    b=c.BoundBox
    report['lid_source_collisions'].append([aa.Name,bb.Name,round(c.Volume,6),[b.XMin,b.YMin,b.ZMin,b.XMax,b.YMax,b.ZMax]])
(OUT/'validation.json').write_text(json.dumps(report,indent=2))
if not report['passed']:raise RuntimeError('Fit check failed; inspect validation.json before export.')
stage('All geometry and clearance checks passed')

# Only actual printed parts. Each mesh receives a deliberate print orientation.
exported=[]
for o in printed:
 shape=o.Shape.copy()
 if o.Name in ['RearLid','BatteryTray']:shape.rotate(V(0,0,0),V(1,0,0),180)
 elif o.Name=='ChargeCover':shape.rotate(V(0,0,0),V(0,1,0),-90)
 bb=shape.BoundBox;shape.translate(V(-bb.XMin,-bb.YMin,-bb.ZMin))
 mesh=MeshPart.meshFromShape(Shape=shape,LinearDeflection=.10,AngularDeflection=.18,Relative=False)
 assert mesh.isSolid(),'Open STL: '+o.Name
 report['parts'][o.Name]['stl_closed']=True
 report['parts'][o.Name]['stl_min_z_mm']=shape.BoundBox.ZMin
 mesh.write(str(OUT/(o.Name+'.stl')))
 Part.export([o],str(OUT/(o.Name+'.step')))
 exported.append(o.Name)
# Do not export the reference bracket or electronic envelopes into print files.
Part.export(all_final,str(OUT/'MainEnclosure_assembly.step'))
preview=[]
for o in all_final+all_refs+[bracket]:
 shape=o.Shape.copy()
 if o!=bracket:shape.Placement=installed.multiply(shape.Placement)
 verts,faces=shape.tessellate(.22)
 preview.append({'name':o.Name,'vertices':[[v.x,v.y,v.z] for v in verts],'faces':[list(f) for f in faces],
   'colour':colors[o.Name],'printed':o in all_final,'reference':o in all_refs})
(OUT/'preview-meshes.json').write_text(json.dumps(preview))
# Local coordinates for clear internal-layout and print-orientation previews.
local=[]
for o in all_final+all_refs:
 verts,faces=o.Shape.tessellate(.22)
 local.append({'name':o.Name,'vertices':[[v.x,v.y,v.z] for v in verts],'faces':[list(f) for f in faces],'colour':colors[o.Name]})
(OUT/'local-meshes.json').write_text(json.dumps(local))
(OUT/'parameters.json').write_text(json.dumps(P,indent=2))
(OUT/'print-parts.json').write_text(json.dumps({'stls':exported,'quantities':{name:(4 if name=='MountSpacer0' else 1) for name in exported},'display_clamps':'both supplied; distinct handed hole locations'},indent=2))
paths=[]
for face in gasket_shape.Faces:
 if abs(face.BoundBox.ZMin-.6)<1e-6 and abs(face.BoundBox.ZMax-.6)<1e-6:
  for wire in face.Wires:paths.append([[v.x,v.y] for v in wire.discretize(Deflection=.04)])
(OUT/'rear-seal-paths.json').write_text(json.dumps(paths))

if App.GuiUp:
 import FreeCADGui as Gui
 for o in doc.Objects:
  if o.ViewObject:o.ViewObject.Visibility=False
 for o in all_final+[r for r in all_refs if r.ShowInAssembly]+[bracket]:
  o.ViewObject.Visibility=True;o.ViewObject.ShapeColor=colors[o.Name];o.ViewObject.LineColor=(.12,.17,.19)
  o.ViewObject.DisplayMode='Flat Lines'
 window.ViewObject.Transparency=85
 case.ViewObject.Visibility=True;prints.ViewObject.Visibility=True;refs.ViewObject.Visibility=True;build.ViewObject.Visibility=False
 Gui.activeDocument().activeView().viewAxonometric();Gui.activeDocument().activeView().fitAll()
doc.recompute();doc.saveAs(str(OUT/(NAME+'.FCStd')))
report['print_meshes_validated']=True
(OUT/'validation.json').write_text(json.dumps(report,indent=2))
stage('Saved native geometry')
