"""Optional print test: compare three panel-hole sizes using one real switch."""
import os,json
from pathlib import Path
import FreeCAD as App
import Part,MeshPart
root=Path(os.environ.get('BOATSPEED_CASE_OUTPUT',str(Path(__file__).resolve().parents[2] / 'output/main-enclosure-v2-rebuild')))
doc=App.newDocument('ButtonHoleFitTest')
blank=Part.makeBox(52,28,3.2)
for x,d in [(10,12.2),(26,12.4),(42,12.6)]:
 blank=blank.cut(Part.makeCylinder(d/2,4,App.Vector(x,16,-.2)))
 wires=Part.makeWireString(str(d),'/usr/share/fonts/truetype/dejavu/','DejaVuSans.ttf',2.4)
 text=Part.makeCompound([Part.makeFace(w,'Part::FaceMakerBullseye') for w in wires])
 bb=text.BoundBox;text.translate(App.Vector(x-(bb.XMin+bb.XMax)/2,3-bb.YMin,2.7))
 blank=blank.cut(text.extrude(App.Vector(0,0,1)))
obj=doc.addObject('Part::Feature','ButtonHoleFitTest');obj.Shape=blank
assert blank.isValid() and len(blank.Solids)==1
mesh=MeshPart.meshFromShape(Shape=blank,LinearDeflection=.08,AngularDeflection=.15,Relative=False)
assert mesh.isSolid()
mesh.write(str(root/'OPTIONAL_ButtonHoleFitTest.stl'))
Part.export([obj],str(root/'OPTIONAL_ButtonHoleFitTest.step'))
(root/'button-fit-test.json').write_text(json.dumps({'optional':True,'size_mm':[52,28,3.2],
 'holes_left_to_right_mm':[12.2,12.4,12.6],'case_hole_mm':12.4,'closed_mesh':True,
 'instructions':'Print flat with the same material/profile as the case. Test one actual switch at a time. Choose a free sliding fit without forcing. Retaining nut and seal must seat flat; change ButtonHoleDiameter and regenerate if 12.4 does not fit.'},indent=2))
