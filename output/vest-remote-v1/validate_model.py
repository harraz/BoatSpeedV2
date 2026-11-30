"""Reopen and verify the delivered FreeCAD model; no graphical session needed."""
import os,json,zipfile
import FreeCAD as App
import Part
ROOT=os.path.dirname(os.path.abspath(__file__))
path=os.path.join(ROOT,'BoatSpeed_Vest_Remote_v1.FCStd')
doc=App.openDocument(path)
report={'opened':True,'freecad_version':App.Version()[:3],'errors':[], 'parameter_checks':[], 'checks':{}}
doc.recompute()
report['errors']=[{'name':o.Name,'error':o.getStatusString()} for o in doc.Objects if 'Invalid' in o.State]
assert not report['errors'],report['errors']
printed=['MainShell','FrontBezel','RearLid','CarrierTray','Paddle0','Paddle1','Paddle2']
for name in printed:
    shape=doc.getObject(name).Shape
    assert shape.isValid() and len(shape.Solids)==1 and shape.Volume>0,name
report['checks']['seven_printable_valid_single_solids']=True
assert doc.RearGasket.Shape.isValid() and len(doc.RearGasket.Shape.Solids)==1
report['checks']['rear_gasket_one_piece']=True
with open(os.path.join(ROOT,'fit-check.json')) as f:fit=json.load(f)
assert not fit['intersections'],fit['intersections']
report['checks']['nominal_clashes']=fit['intersections']

sheet=doc.getObject('Dimensions')
def cell_for(alias):
    for row in range(2,90):
        if sheet.getAlias('B'+str(row))==alias:return 'B'+str(row)
    raise ValueError(alias)
original_volume=doc.MainShell.Shape.Volume
for alias,val in [('CaseWidth',82),('CaseHeight',62),('FrontTop',21),('ButtonPitch',19)]:
    cell=cell_for(alias);old=sheet.get(cell)
    sheet.set(cell,str(val));doc.recompute()
    errors=[o.Name for o in doc.Objects if 'Invalid' in o.State]
    assert not errors,(alias,errors)
    for name in printed:assert doc.getObject(name).Shape.isValid(),(alias,name)
    if alias=='CaseWidth':assert abs(doc.MainShell.Shape.BoundBox.XLength-val)<1e-6
    if alias=='CaseHeight':assert abs(doc.MainShell.Shape.BoundBox.YLength-val)<1e-6
    if alias=='FrontTop':assert abs(doc.MainShell.Shape.BoundBox.ZMax-val)<1e-6
    report['parameter_checks'].append({'parameter':alias,'trial_mm':val,'valid_recompute':True})
    sheet.set(cell,str(old));doc.recompute()
assert abs(doc.MainShell.Shape.Volume-original_volume)<1e-5
report['checks']['restored_original_geometry']=True

# Button-to-sheet and button-to-switch starting gaps.
report['checks']['buttons']=[]
for i in range(3):
    paddle=doc.getObject('Paddle'+str(i)).Shape
    switch=doc.getObject('TactileSwitch'+str(i)).Shape
    report['checks']['buttons'].append({
      'index':i,'membrane_gap_mm':round(doc.FrontMembrane.Shape.BoundBox.ZMin-paddle.BoundBox.ZMax,4),
      'actuator_gap_mm':round(paddle.BoundBox.ZMin-switch.BoundBox.ZMax,4),
      'travel_assumption_mm':.25})
    moved=paddle.copy();moved.translate(App.Vector(0,0,-.3))
    assert moved.common(doc.MainShell.Shape).Volume<.015
    assert moved.common(doc.CarrierTray.Shape).Volume<.015
report['checks']['paddles_clear_shell_at_0_3_mm_downstroke']=True

# Verify that the loaded rear lid can approach straight from below. Static fit
# alone would miss components that cannot pass through the service opening.
moving=['RearLid','RearGasket','C3Board','C3USB','C3Chip','C3Antenna','Battery','PowerBay','BatteryPlug']
fixed=['MainShell','CarrierTray','ButtonPCB']+['TactileSwitch'+str(i) for i in range(3)]+['Paddle'+str(i) for i in range(3)]
clashes=[]
for offset in [-15,-10,-7,-5,-3,-1,0]:
    for a in moving:
        shape=doc.getObject(a).Shape.copy();shape.translate(App.Vector(0,0,offset))
        for b in fixed:
            other=doc.getObject(b).Shape
            if not shape.BoundBox.intersect(other.BoundBox):continue
            volume=shape.common(other).Volume
            if volume>.015:clashes.append({'offset':offset,'a':a,'b':b,'volume':round(volume,4)})
assert not clashes,clashes
report['checks']['loaded_lid_insertion_sampled_mm']=[-15,-10,-7,-5,-3,-1,0]
report['checks']['loaded_lid_insertion_clashes']=clashes

# STL mesh manifoldness from the independently exported files.
import Mesh
meshes={}
for name in printed:
    mesh=Mesh.Mesh(os.path.join(ROOT,name+'.stl'))
    meshes[name]={'closed':mesh.isSolid(),'facets':mesh.CountFacets,'volume_mm3':round(abs(mesh.Volume),3)}
    assert mesh.isSolid(),name
report['checks']['stl_meshes']=meshes
with zipfile.ZipFile(path) as z:
    assert z.testzip() is None
    assert 'GuiDocument.xml' in z.namelist() and 'thumbnails/Thumbnail.png' in z.namelist()
report['checks']['zip_integrity_and_thumbnail']=True
App.closeDocument(doc.Name)  # Do not save trial geometry over delivered file.
with open(os.path.join(ROOT,'validation.json'),'w') as f:json.dump(report,f,indent=2)
print(json.dumps(report,indent=2))
