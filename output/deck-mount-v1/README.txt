BOATSPEED V2 - MAIN DEVICE DECK BRACKET - FIT PROTOTYPE V1
2026-11-29

OPEN THIS
BoatSpeed_Deck_Mount_v1.FCStd: native FreeCAD model with construction sketches.
DeckBracket.step: bracket only, for other CAD programs.
DeckBracket.stl: ONE printable bracket. Nothing else needs printing.
preview.png: bracket, illustrative lines and provisional enclosure outline.
bracket-only.png: actual printable solid, with references hidden.
rear.png: reinforcing ribs viewed from mast side.
side.png: orthographic side view with fixed tilt indicated.
deck-footprint.svg: base and upright projection at 1:1, print at 100%.

WHAT THE DESIGN DOES
Fixed 15 degree lean from vertical, top toward the mast. Display faces aft/up.
Two rounded windows take the lines THROUGH the lower upright.
A centre rib and two outer ribs reinforce the upright from the mast side.
The base underside is flat for evaluating a deck attachment.
No pivots. No hull drilling holes. No changes to the vest remote files.

ORIENTATION AND CURRENT DIMENSIONS (mm)
X: across the boat; +Y: aft toward sailor; +Z: up from deck.
Base 130 wide x 82 fore/aft x 5 thick, with R8 corners.
Upright 120 wide x 135 along its tilted face x 5 thick.
Two windows each 36 wide x 29 along tilted face, R6 corners.
Window centres X = -28 and +28. Central web is 20 wide.
Windows run from local height 3 to 32 above the upright's lower edge.
These are opening dimensions; they are NOT a claim about usable line travel.
The central rib is 6 thick; outer ribs are 5 thick.
Four enclosure attachment slots are 4.5 x 10, at 84 x 64 centre spacing.
Slots are provisional; final case bosses, nuts and screws are not designed.
No mounting hardware or deck adhesive is supplied by these CAD files.

COLOURED REFERENCE OBJECTS - DO NOT PRINT
Blue box: provisional 120 x 100 x 40 main-enclosure allowance, NOT a shell.
Dark rectangle: earlier 95 x 59 display BOARD footprint, NOT glass aperture.
Orange discs: three 12 mm panel-hole markers, NOT full button geometry.
Blue/red cylinders: illustrative 8 mm line envelopes through the windows.
The allowance is a size study. It does not prove all electronics fit inside.
No battery support platforms, battery solid or electronics are in the STL.
components.json records the supplied Amazon links and verified/unknown sizes.

BEFORE A FULL PRINT
Measure the actual available deck area, line spacing and line height.
Check the full cleat-release movement (lines lifted as well as pulled aft),
slack lines, knots/splices, and vang/boom clearance with the boat rigged.
Cut out the 1:1 footprint first, then use a cheap small/low-resolution fit print.
The model clears 8 mm straight test cylinders at 18 positions; it cannot
establish the control lines' actual moving paths on your boat.
Confirm the final case footprint, depth, mounting bosses and mass.
The deck attachment and backup retention still need to be established.

PRINTING
Import ONLY DeckBracket.stl. It is one watertight connected part in millimetres.
The flat base underside is already at Z=0; place it flat on the bed.
Inspect supports/bridging at the tops of the two windows and small slots.
Do not assume a support-free print: slicer, material and printer differ.
Keep support scars and rough layer edges away from the running lines.
This is a fit prototype. Strength, fatigue and on-water retention are untested.

EDITING
The model uses native Sketcher profiles, Part extrusions, unions and cuts.
Expand Construction to inspect each step. The final DeckBracket stays visible.
The sketches use fixed geometry generated from the macro parameters.
For consistent regeneration, edit PARAMETERS near the top of
build_deck_mount.FCMacro and run it in FreeCAD's Macro menu.
Close an existing document with the same name first. Output defaults to the
macro's directory. Rerunning overwrites that folder's generated files.
parameters.json and DesignNotes are records, not live driving spreadsheets.
Sketch constraint changes can be made manually, but do not automatically
update the other features' related dimensions. The macro is the source.

VALIDATION
validation.json: solid validity, one solid, closed STL, tilt and probe clearance.
gui-validation.json: separate FreeCAD GUI process reopened the FCStd and
checked native view providers, sketches, bracket and reference visibility.
preview images are software renders of actual CAD tessellations, not AI images.
Passing geometry checks does not establish physical fit or load capacity.

DESIGN REFERENCES
User-supplied reinforced upright bracket photo and installed Nautalytics photo.
Velocitek deck attachment example: https://www.velocitek.com/products/deck-bracket
Nautalytics bracket: https://www.nautalytics.com/alloy-compass/4sbkqjsfsg05a6wqr8lwj37dsdmsf1-k2bgw
These are design references, not a claim of compatible hardware or copied dimensions.
The 15 degree angle was agreed as a photo estimate; it is not a measured manufacturer dimension.
