import os,json,traceback,faulthandler
from pathlib import Path
root=Path(os.environ.get('BOATSPEED_CASE_OUTPUT', str(Path(__file__).resolve().parents[2] / 'output/main-enclosure-v2-rebuild')))
fault=(root/'gui-stack.txt').open('w');faulthandler.enable(file=fault);faulthandler.dump_traceback_later(40,repeat=True,file=fault)
def mark(t):
 with (root/'gui-progress.txt').open('a') as f:f.write(t+'\n')
try:
 import FreeCAD as App
 import FreeCADGui as Gui
 Gui.showMainWindow()
 Gui.getMainWindow().hide()
 mark('GUI initialized')
 doc=App.openDocument(str(root/'BoatSpeed_Main_Enclosure_v2.FCStd'))
 mark('Geometry opened')
 colors={p['name']:tuple(p['colour']) for p in json.loads((root/'preview-meshes.json').read_text())}
 for o in doc.Objects:
  if o.ViewObject:o.ViewObject.Visibility=False
 mark('Construction visibility cleared')
 for o in list(doc.PrintedParts.Group)+[r for r in doc.Components.Group if r.ShowInAssembly]+[doc.DeckBracketReference]:
  o.ViewObject.ShapeColor=colors[o.Name];o.ViewObject.LineColor=(.12,.17,.19)
  o.ViewObject.DisplayMode='Flat Lines';o.ViewObject.Visibility=True
 doc.ClearWindow.ViewObject.Transparency=85
 doc.Instrument.ViewObject.Visibility=True;doc.PrintedParts.ViewObject.Visibility=True;doc.Components.ViewObject.Visibility=True
 doc.Construction.ViewObject.Visibility=False
 Gui.activeDocument().activeView().viewAxonometric()
 Gui.activeDocument().activeView().fitAll()
 mark('Native visibility and camera set')
 # Do not recompute hundreds of booleans in the offscreen GUI. Headless build
 # already recomputed/validated them; this step adds native view providers.
 doc.save()
 mark('Native GUI document saved')
 os._exit(0)
except Exception:
 (root/'gui-finish-error.txt').write_text(traceback.format_exc());mark('Failed')
 os._exit(1)
