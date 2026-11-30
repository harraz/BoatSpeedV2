import os,json,sys,traceback
from pathlib import Path
root=Path(os.environ.get('BOATSPEED_CASE_OUTPUT', str(Path(__file__).resolve().parents[2] / 'output/main-enclosure-v2-rebuild')))
try:
 import FreeCAD as App
 import FreeCADGui as Gui
 Gui.showMainWindow()
 from PySide import QtWidgets
 doc=App.openDocument(str(root/'BoatSpeed_Main_Enclosure_v2.FCStd'))
 # Cached B-reps were recomputed and checked in the headless build.
 messages='\n'.join(w.toPlainText() for cls in (QtWidgets.QTextEdit,QtWidgets.QPlainTextEdit)
      for w in Gui.getMainWindow().findChildren(cls))
 parts={o.Name:{'valid':o.Shape.isValid(),'solids':len(o.Shape.Solids),'volume_mm3':o.Shape.Volume}
      for o in doc.PrintedParts.Group}
 report={'opened_in_gui':True,'freecad_version':App.Version()[:3],'object_count':len(doc.Objects),
   'parts':parts,'native_view_providers':all(o.ViewObject is not None for o in doc.Objects),
   'construction_hidden':not doc.Construction.ViewObject.Visibility,
   'main_shell_visible':bool(doc.MainShell.ViewObject.Visibility),
   'clear_window_transparency':doc.ClearWindow.ViewObject.Transparency,
   'embedded_file_read_error':'Reading failed from embedded file' in messages,
   'invalid_objects':[o.Name for o in doc.Objects if 'Invalid' in o.State],
   'case_placement':str(doc.Instrument.Placement)}
 report['passed']=all([report['native_view_providers'],report['construction_hidden'],report['main_shell_visible'],
      not report['embedded_file_read_error'],not report['invalid_objects'],
      all(v['valid'] and v['solids']==1 for v in parts.values()),len(parts)==10])
 (root/'gui-validation.json').write_text(json.dumps(report,indent=2))
 if not report['passed']:raise RuntimeError('GUI reopen verification failed')
 os._exit(0)
except Exception:
 (root/'gui-check-error.txt').write_text(traceback.format_exc())
 os._exit(1)
