BOATSPEED - THREE-BUTTON VEST REMOTE - MECHANICAL FIT MODEL v1
===========================================================

START HERE
Project location: BoatSpeedV2/BoatSpeedV2/output/vest-remote-v1/
Open BoatSpeed_Vest_Remote_v1.FCStd in FreeCAD (verified with FreeCAD 1.1.4). Press 0 for the isometric view, then V followed by F
to fit the model. No additional workbench or Python module is required.

This is a reviewable mechanical prototype, not a physically tested fit,
finished electrical design, or waterproof-certified enclosure.

WHAT IS INCLUDED
- Native FCStd, with Dimensions spreadsheet and native construction history.
- An assembled STEP file and a STEP/STL file for each printable part.
- Assembled, internal, and exploded PNG previews of the actual CAD geometry.
- A 1:1 SVG cutting template for the front silicone sheet and rear gasket.
- The generating FreeCAD macro and preview script.
- fit-check.json and validation.json with the geometric verification results.

SIZE
80 mm wide x 60 mm high x 22.4 mm deep, excluding the rear webbing bridge.
Overall depth including the bridge: 26.7 mm.
Three button centres: (20,42), (40,42), (60,42) mm in the front XY plane.
Coordinates are measured from the lower-left corner of the enclosure.
Button spacing: 20 mm. Button openings: 10.4 mm diameter.
The body has 8 mm corner radii, 3 mm main walls, and a 2 mm front roof.

SEVEN PRINTABLE PARTS
A MainShell.stl       Main enclosure, with engraved PORT / REF / STBD legends.
B FrontBezel.stl      Six-screw frame that clamps an unbroken silicone sheet.
C RearLid.stl         Rear lid, locating lip, gasket groove, electronics supports,
                     and integral bridge for 20 mm webbing.
D CarrierTray.stl     Removable support for a 56 x 14 x 1.6 mm button PCB strip.
E Paddle0.stl         Port captive paddle.
E Paddle1.stl         Reference captive paddle.
E Paddle2.stl         Starboard captive paddle.

FCStd and STEP parts retain assembled coordinates. Each STL is independently
translated onto z=0; they do not retain relative assembly positions.

PURCHASE TARGETS - AMAZON US ONLY
Controller: Aideepen ESP32-C3 SuperMini, ASIN B0GQM4SRS3
https://www.amazon.com/dp/B0GQM4SRS3
Fit assumption: PCB 22.52 x 18 x 1.6 mm, without soldered pin headers.
USB connector, chip, and antenna are approximate visual envelopes. This is
a generic SuperMini mechanical assumption, not a verified drawing of the
exact Aideepen batch. Measure your board before printing the final version.

Selected battery: EEMB LP403048, protected 3.7 V nominal, 500 mAh pouch pack,
ASIN B095W6742D
https://www.amazon.com/dp/B095W6742D
The Amazon listing gives 50 x 30.5 x 4.3 mm (pack, excluding wires/plug).
The CAD uses those dimensions. Confirm actual pack dimensions, connector
polarity, and lead routing. The guides leave the pouch loose; use thin,
removable insulating foam/tape on its support. No screw or clip presses
on the pouch. Battery life and the final radio burst/current margin have
not been measured. Availability is not guaranteed by this model.

Switch size target: DAOKI 6 x 6 x 4.3 mm momentary tact switches,
ASIN B07X8S99RH
https://www.amazon.com/dp/B07X8S99RH
The switches and PCB are reference envelopes. A custom/perfboard strip
must be prepared. The model does not assert that the switch solder tails
match a particular perfboard. Check them before fabricating the strip.

POWER CIRCUIT - IMPORTANT OPEN ITEM
The purple 21 x 18 x 4 mm block is RESERVED SPACE, not an actual selected
charger/regulator board. The final circuit still needs a 1-cell LiPo charger
with suitable charging current and a regulated supply suitable for the C3.
A fully charged LiPo reaches 4.2 V: do not wire it directly to the 3V3 pin.
The SuperMini USB connector does not establish a battery charging function.
No exposed USB opening is provided. Open the rear lid to access the battery
and future charger; disconnect/charge the battery with the correct charger.
USB cable service may require releasing the C3 from its cradle or removing
the battery. Cable housing size has not been fitted in this first model.

SILICONE AND SEALING
Use solid silicone sheet, nominally 0.8 mm thick, as the design starting point.
Front: cut one 58 x 20 mm rounded rectangle, radius 2 mm.
Do not cut holes in it for the buttons or screws. It is continuous.
Rear: one-piece perimeter gasket with four connected annular screw-sealing
pads and 3 mm screw holes. Use the supplied CAD-derived SVG outline. It is
not a plain rectangular ring. Its main outer envelope is 78.4 x 58.4 mm.
Use the SVG at 100% and verify its 50 mm scale bar before cutting.

The front seat and rear groove are 0.2 mm deep. The printed compression
stops leave a 0.4 mm gap, giving 0.6 mm installed perimeter thickness for
the nominal 0.8 mm sheet (25% compression). Actual material thickness,
hardness, printing accuracy and screw force can change the result.

In the CAD, the whole front sheet is shown flat at installed perimeter
thickness. A real sheet will bulge/deflect locally over each button; that
flexible deformation is not simulated. Starting rest gaps are 0.1 mm
between the paddle and sheet and about 0.05 mm between paddle and switch.
Assumed switch stroke for the clearance check is 0.25 mm, not a measured
specification for the exact delivered switch. Adjust/shim after a fit print.
The buttons must release fully with no permanent preload.

The front screws are outside the front sheet. The rear screws pass through
the gasket's four annular sealing pads into blind body bosses; these local
seals are necessary to keep water from entering around the rear screws.
Rear locating-lip reliefs clear the corner bosses during lid insertion.
Smooth the sealing lands and remove print ridges.
Printed walls can leak even when the gasket seals. Test the EMPTY assembled
case for leaks and then for button operation before installing electronics.
No IP rating, capsize survival, or saltwater durability is established by CAD.

FASTENERS - STARTING TARGETS, VERIFY AGAINST REAL SCREWS
6 x M2 x 6 mm low-profile pan-head screws for the front frame.
    Frame clearance 2.2 mm; head pocket 4.1 mm dia x 1 mm deep.
    Body pilot 1.6 mm. Screw head diameter should be <=4 mm.
4 x M2.5 x 8 mm countersunk screws for the rear lid.
    Lid clearance 2.8 mm; 90-degree head recess approximately 5.3 mm dia.
    Body pilot 2.1 mm; pilot end is blind at z=9.5 mm.
2 x M2 x 6 mm pan-head screws for the button PCB carrier, inserted from rear.
    Carrier clearance 2.2 mm; body pilot 1.6 mm.
Pilots are printed plastic starting points, not pre-tapped metal threads.
Test on a small print, clear/drill/tap as needed, and avoid overtightening.
Do not substitute longer screws without checking the blind-hole depth.

ASSEMBLY ORDER
1. Deburr the printed parts, especially the paddle faces and seal lands.
2. With the shell rear-facing up, insert all three paddles from the rear.
   Their larger flanges retain them behind the front roof.
3. Prepare the switch PCB strip and fit it in its carrier. Secure along the
   support ledges with removable insulating tape/adhesive as appropriate.
   Screw the carrier into the two body bosses. Check every switch releases.
4. Fit the continuous front silicone sheet in its shallow seat, then the
   bezel. Tighten the six screws evenly until the compression stops contact.
5. First conduct empty-case fit/leak tests. The initial print is for fitting.
6. The rear lid supports the battery and C3. Retain the C3 with a removable
   insulating tape tab; the modeled cradle is not a proven snap fit. Keep
   the antenna end free of metal, cell foil, wires and conductive filament.
7. Route power wiring beside the battery. Fit the final power circuit only
   after its dimensions and electrical operation are established. Leave
   slack for lid removal, but keep wires off the gasket and screw pilots.
8. Fit the rear gasket and close the lid evenly with the four rear screws.
9. Thread 20 mm webbing through the rear bridge and attach it to a suitable
   PFD attachment point. The bridge is a mounting concept, not tested
   load-bearing/safety equipment. A separate retaining tether is sensible.

PRINTING
Use non-conductive material. PETG/ASA are reasonable candidate materials;
this model does not validate UV, temperature, water or structural performance.
Start with a fit print at about 0.2 mm layers, then adjust clearances to your
printer. Add enough perimeter walls for sealing and screw engagement.
The shell's rear ledge and the lid's double-sided strap bridge/supports need
appropriate slicer orientation/supports. These STL positions are not a claim
of support-free printability. Review each layer in the slicer before printing.
Print the three paddles on their flanges and smooth their upper edges.
Do not print the battery, PCB, power block, screws or silicone references.

EDITING
Open Dimensions and edit column B, then recompute. All entries are numerical
millimetres. Native expressions drive the shell, lid, gasket, front stack,
button spacing and component envelopes. The exact support/guide placements
and several clearances are layout constants in the macro. Changing a battery
envelope does not automatically redesign the guides or prove a new fit.
Major size changes require reviewing the native history or editing the macro.

Toggle the space bar on parts/groups to see inside. Initial view shows only
the enclosure, paddles and silicone. Electronics/reference parts are in the
'03 Electronics and cut silicone' group. Turn them on and hide the shell to
inspect the layout. The fully exploded view is supplied as PNG, not a FreeCAD
Assembly workbench animation.

VALIDATION AND LIMITS
The seven printable results are each one valid, positive-volume solid.
Nominal assembled printable parts and electronics have no volumetric clashes
above the 0.015 mm^3 reporting tolerance. Intentional screw/pilot engagement
is excluded. The loaded rear lid was also translated through seven sampled
insertion positions to check assembly access. The file was reopened and
selected spreadsheet dimensions were
changed, recomputed and restored as recorded in validation.json.
The corrected file was also saved and reopened through FreeCAD's GUI,
including its view providers (gui-validation.json). Native GUI display data
replaces the original hand-built GuiDocument.xml that caused a read error.
This offscreen GUI check validates loading, not an OpenGL viewport render.

This checks CAD consistency, not manufacturing fit, material flex, radio
range, battery lifetime, charging safety, retention strength or waterproofing.

REGENERATING
Run build_vest_remote.FCMacro from FreeCAD's Macro menu. It writes outputs
beside the macro, or to VEST_REMOTE_OUTPUT if that environment variable is set.
The optional engraved legends use an installed DejaVuSans/FreeSans/Arial font;
saved FCStd/STEP/STL legends do not need fonts to reopen.
make_previews.py is an optional headless renderer using numpy and Pillow.

The preview script preserves native GuiDocument.xml unchanged and only
updates the embedded PNG thumbnail. A plain headless geometry-open test
does not test GUI XML. Run the generating macro in FreeCAD's graphical
application so FreeCAD creates its own display data when saving.

GUI FILE FORMAT REFERENCE
FreeCAD 1.1.4 native GUI document reader (including required Camera data):
https://github.com/FreeCAD/FreeCAD/blob/1.1.4/src/Gui/Document.cpp#L1896-L1985
