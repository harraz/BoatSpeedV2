BOATSPEED V2 - MAIN INSTRUMENT ENCLOSURE - WIRING-SPACE FIT PROTOTYPE V2
2026-11-30

OPEN AND REVIEW
BoatSpeed_Main_Enclosure_v2.FCStd opens the case on the existing deck bracket.
Construction is hidden; PrintedParts and visible component references are grouped.
preview.png: installed enclosure, FOUR buttons and the charging cover.
wiring-space.png: orange provisional plug envelopes and dashed cyan wiring bays.
The cyan outlines are reserved EMPTY SPACE, not parts to print.
charging-access.png: charging cover removed, showing its access opening.
inside.png: rear opened, component references in their assembled positions.
rear-lid.png: actual rear-lid supports, without the electronics hiding them.
exploded.png: exploded arrangement of the assembly.
MainEnclosure_assembly.step: printable enclosure solids in assembled positions.
The original deck bracket, vest remote and 44 mm enclosure v1 are preserved.
This 60 mm case needs its matching v2 shell AND v2 rear lid; do not mix revisions.

WHAT IS INCLUDED
Main shell with the display opening and four matching momentary panel switches:
PORT on the right side wall and STBD on the left side wall, facing the display.
REF is on the upper edge/top wall. POWER is on the front below the display.
All four switches use the user's measured 8 mm depth behind their panel.
A bonded clear front window, screw-fastened rear lid, perimeter rear gasket,
six individually gasketed rear screw paths, a removable thin battery tray,
two display clamps, D1 mini and boost-board tie-down shelves, and an FW10 shelf.
The side has a 26 x 15 mm charging access opening and a removable,
gasketed cover marked USB-C. Remove its two screws to access the booster socket.
No separate bulkhead connector or cable extension is assumed.
This is a mechanical and wiring-space prototype. Physical assembly is unverified.

SIZES AND ASSUMPTIONS
Case: 120 x 110 x 60 mm before projecting button heads, side cover and spacers.
With the assumed button heads, envelope is about 137.4 x 118.7 x 68.7 mm;
the four rear spacers add another 1.5 mm depth. Verify actual button heads.
Compared with the bracket's original size placeholder, height grows by 10 mm
above the bracket and depth grows by 20 mm. The line openings stay clear.
The bracket interface remains 84 x 64 mm between fastener centres.
Four 1.5 mm spacers separate the rear lid from the bracket.

DISPLAY - Amazon B0HDBJ17TL:
Listing specifies module 94.84 x 59.19 x 6.3 mm and active area 73.44 x 48.96.
The PCB thickness (1.6), panel layers and exact corner-foot heights are assumed.
The 98 x 63 aperture exposes the board outline through the larger clear window.
The clamp feet touch PCB corners; confirm they avoid components and solder pads.
Do not press on the LCD glass. Add thin insulating pads at clamp contact points.
Headers and plugs need physical clearance checks before final assembly.

BUTTONS - Amazon B09YTWYFZ7:
STARELO PBS-33B, momentary; nominal 12 mm mounting hole. Model holes are 12.4.
Panel thickness is 3 mm on the front and 3.2 mm on the side/top walls.
All four have the USER-MEASURED 8 mm rear depth, starting at the inner panel.
Head allowance is 17.5 mm diameter / 8.7 protrusion. Nut allowance is OD17 x 3.
Head and nut dimensions still need checking against the actual switches.
All switches now have 16 mm local space behind their 8 mm bodies for leads or
inline connector ends. Side buttons moved toward the front to clear the rear
boards; an additional 8 mm turning space follows each tack-button lead space.
Flexible wire routing and actual terminal/connector shape still need checking.
The upper tray corners and nearby lid screws are arranged to clear side switches.
Install each switch's appropriate panel seal; a switch listing alone does not
establish the complete enclosure's water resistance.

BATTERY - Amazon B08215B4KK:
EEMB LP103395, listing 97 x 33.5 x 10.3 mm, typical 3700 mAh, approx. 74 g.
Pack is separate from the STL. A 1.6 mm tray supports it from behind, with
0.6 mm padding allowance, clearance guides and slots for a gentle retaining strap.
There is 2 mm depth clearance from the pack to the blind bracket-mount bosses.
The tray has reliefs around the bosses and insertion-clearance notches.
Wires and the plug are additional to the pack size; route them in the reserved space.
The tray does not squeeze the pouch; the printed guides are positional stops.

BOOSTER - Amazon B0GRV7F1LJ:
User measured 20 x 26 x 10.7 mm. Model orients 26 along X toward the charging
opening and 20 along Y. Verify which physical edge carries the USB-C socket.
The board rests on a larger tie-down shelf; align the actual socket in the opening
before fixing its position. The socket shown is illustrative, not a measured model.
The access opening admits a plug body; verify your actual charging cable fits.

MCU - Existing D1 mini ESP8266, not the ESP32-C3 vest remote:
34.2 x 25.6 x 12 mm allowance includes assumed header/component height.
Two additional connector-row envelopes allow 16 mm straight projection and
inward right-angle housings, with another 8 mm for straight-lead turns.
Use insulation and removable ties on the shelf; no guessed PCB holes are imposed.
Open the rear for firmware/programming access to the D1's own USB socket.

FW10 - Amazon B0GWH7XPKC:
20 x 20 x 8.3 mm allowance; actual module dimensions still need checking.
The cradle is horizontal when the boat is level on the 15 degree deck bracket.
This keeps the GPS patch facing upward and the compass level at rest.
Boat heel still tilts the compass; this mount does not provide tilt compensation.
The shelf has tie slots. Verify the sensor's heading-axis direction in the firmware.

POWER BUTTON - ELECTRICAL DESIGN STILL REQUIRED
These switches close only while pressed. The POWER cutout and switch body are
included mechanically. A momentary switch alone will not latch battery power on.
Confirm the boost board's key-control behaviour or add a suitable latch circuit.
A 22 x 18 x 8 mm reference region is reserved for that circuit; no circuit,
new GPIO assignment, power wiring or firmware change is included in this CAD task.

WIRING AND SERVICE ACCESS - NEW IN REVISION 2
Case depth increased from 44 to 60 mm; the component layout stays on the
removable rear lid, with a removable battery tray. The lid IS the electronics
carrier: no separate carrier or extra purchase is required.
There is a 60 x 32 x 16 mm EMPTY bay ahead of the battery for cable slack,
and a 76 x 6 x 16 mm routing corridor below the battery footprint.
Six slotted cable-tie eyes are joined to the shell walls. Secure bundles there;
keep wire loops away from the gasket, screws and pouch battery.

USER CONNECTORS: mixture / not sure. Actual Dupont plugs have not been measured.
ORANGE references in FreeCAD and wiring-space.png reserve plug volume; they
are not exact models and are NOT printed. Cyan outlines reserve empty wiring
space, also NOT printed. Housings, exposed pins and wire strain relief all count.
TFT: assume its nine-pin header is on the LEFT SHORT PCB EDGE in landscape.
Both short-edge clamps have central reliefs. The housing envelope allows
16 mm projection from PCB back, plus an 8 mm cable-turn layer ahead of battery.
The modeled 16 + 8 allowance leaves 0.8 mm to the battery envelope; do not
press plugs or taut wires against the pack. Verify the actual installed stack.
Alternative right-angle plugs must face INWARD; outward-facing headers could
hit the shell and may require rotating a board or changing a jumper lead.
D1: two rows reserve straight and inward right-angle housings. FW10 has a
provisional 16 mm cable-exit region; its exact connector location is unverified.
Booster lead room is reserved next to its shelf, using its measured overall size.

Assemble/test the rear-lid electronics on the bench. Prewire the screen and
switches, then bring the two subassemblies together and plug them in.
Leave enough slack on connections crossing front-to-rear to lift the carrier
and reach the plugs. Start with about 80-100 mm EXTRA length for those leads,
then shorten/route only after a dry assembly trial. This length is a planning
allowance: no actual full-length harness or opening motion has been simulated.
Do not hide bulky inline joints under the battery tray or trap them in a seal.
Unplug front connections before fully separating the carrier; never pull on wires.

Validation checks connector envelopes against printed parts and components,
and samples rigid carrier insertion/lifting from 0 through 40 mm displacement.
The cable-turn and slack bays are also checked for hardware intrusion.
Checks do NOT establish finger access, retention of real Dupont plugs, cable
bend stress, abrasion resistance, or successful closure with your actual harness.
Dry-fit all actual plugs and leads BEFORE printing a cosmetic/final case.
Printed tie-eye overhangs and shelves may need slicer supports; keep slots clear.

PRINT ONLY THESE FILES
MainShell.stl       quantity 1   front face flat on bed
RearLid.stl         quantity 1   flat exterior face on bed (already oriented)
BatteryTray.stl     quantity 1   flat back on bed; guides upward (already oriented)
DisplayClamp0.stl   quantity 1   flat face on bed
DisplayClamp1.stl   quantity 1   flat face on bed (different handed hole positions)
ChargeCover.stl     quantity 1   flat face on bed
MountSpacer0.stl    quantity 4   flat washer on bed
That is SEVEN STL files and TEN printed physical pieces, plus the existing bracket.
Do not print the battery, PCB/board references, clear window or silicone gaskets.
Those objects are not present in the supplied STLs.
Each STL is individually oriented and translated to Z=0 in millimetres.
OPTIONAL_ButtonHoleFitTest.stl is an extra 52 x 28 x 3.2 mm test strip.
Print it FIRST with the same material/profile as the case. It has labelled
12.2, 12.4 and 12.6 mm holes. Test one switch at a time; do not force it.
It is a tool for checking fit, not part of the assembled device.
Inspect slicer supports under internal shell feet and the rear lid's shelves/cradle.
Support needs depend on printer and material. Avoid scars on seals and running-line paths.

NONPRINTED ITEMS / HARDWARE
1 clear sheet: 106 x 71 x 1.5 mm, R2 corners; cut to the supplied template.
Window adhesive/sealant: 0.3 mm bond line on the continuous 4 mm perimeter land.
0.8 mm solid silicone sheet for rear and charging-cover gaskets.
4 supplied panel switches, with nuts and appropriate panel seals.
6 M3 x 12 mm countersunk screws for the rear lid (flush heads).
4 M2 x 6 mm screws for display clamps; check the pilot and PCB clearance.
4 M2.5 x 6 mm screws for the battery tray.
2 M2.5 x 8 mm pan-head screws for the charging cover.
4 M4 x 12 mm mounting screws, washers, and M4 heat-set inserts approximately
5.6 mm OD x 6 mm length. Check the inserts you actually buy BEFORE printing.
The blind bores are 8 mm deep; screws must not bottom out or pierce the boss.
With a 5 mm bracket, 1.5 mm spacer and 1 mm washer, M4 x 12 engages about 4.5 mm.
Thin insulating/padding material and removable ties/strap for the electronic boards.
Use suitable nonmagnetic hardware near the compass and verify readings assembled.

SEALS AND CLOSURE
The rear gasket is one connected perimeter with annular pads around all six screws.
Nominal 0.8 mm sheet occupies 0.6 mm installed space (25% geometric compression).
The 0.2 mm lid groove plus 0.4 mm shell/lid stand-off gives that installed space.
Hard stops set the stand-off; do not crush the gasket by tightening harder.
Six blind shell pilots terminate before the front face. Countersunk rear heads
stay flush so they do not hit the deck bracket.
The side gasket has the same nominal/installed thickness and dedicated hard stops.
Its screw pilots are blind and outside the sealed charging opening.
Sand/finish seal lands as necessary; printed layer lines can leak.
Empty-case leak testing is still required before installing electronics for sailing.
No IP rating, immersion capability or on-water strength has been established.

ASSEMBLY ORDER
1. Print the optional hole-fit strip; check nuts, boards, cable plug and inserts.
2. Trial-fit printed parts dry. Remove support material and inspect gasket lands.
3. Bond the clear window into its front recess; allow the chosen sealant to cure.
4. Fit the four switches and their panel seals/nuts. Check the engraved labels.
5. Place the TFT on its PCB-corner feet, add insulating contact pads, then fit
   both display clamps using M2 x 6 screws. The glass must remain free of clamp load.
6. Fit the M4 inserts into the rear lid's blind bosses without breaking through.
7. Fit the D1, booster and FW10 to their shelves using insulating pads and ties.
   Confirm USB-C alignment before securing the booster. Keep the antenna facing up.
8. Pad/strap the battery gently to its separate tray; attach the tray with four
   M2.5 x 6 screws. Route wires clear of the pouch, seal lands and screw points.
9. Prewire/test the modules on the REMOVED rear-lid carrier. Prepare the display
   and button leads before installing them. No soldering should require reaching
   between packed components. Keep the battery disconnected while assembling.
   Reserve cable slack for lifting the carrier and unplugging front connections;
   trial-fit the real harness before final closure. Confirm the power-control scheme.
10. Cut and fit the rear gasket; close the lid evenly with six M3 countersunk screws.
11. Fit the charging gasket and cover with its two M2.5 x 8 screws.
12. Attach the case to the bracket using four spacers and M4 mounting screws.
    The whole case must be removed from the bracket to access the rear-lid screws.
13. Check real line movement, cleat-release travel, boom/vang clearance and visibility.

EDITING AND CHECKS
Native Part boxes/cylinders, unions and cuts are saved with the model.
The macro's P table records key dimensions; some layout coordinates remain in
the construction code. This is NOT an automatically resizing parametric product.
Edit the source and regenerate deliberately, then rerun all fit checks.
Run build_main_enclosure.FCMacro from this directory with FreeCAD's Python
runtime to regenerate geometry. Save native view settings through FreeCAD GUI.
The supplied FCStd already contains genuine FreeCAD GUI settings. The macro locates the
existing deck bracket at the project path. BOATSPEED_BRACKET_STEP can override it.
Close a document with the same name before rerunning. Generated files overwrite
this directory; save manual changes separately first.
validation.json records solid validity, component/part collisions, loaded-lid
insertion samples, existing-bracket fit, line probes, and the FW10 normal direction.
gui-validation.json records a separate native FreeCAD reopening check.
Preview images are renders of the actual model meshes, not generated concept art.
Physical fit remains unverified where component dimensions are labelled allowances.

PRINTING TOLERANCES
The 12.4 mm button holes add 0.4 mm to the nominal 12 mm diameter (0.2 per side).
Do not apply a blanket shrink/scale to the whole case: it also moves screw centres.
Use the optional fit strip and calibrate hole/elephant-foot compensation in the
slicer. If another hole fits better, change ButtonHoleDiameter and regenerate.
The macro records key dimensions but is not fully automatic; inspect all cuts
and rerun its validation after edits. Do not blindly alter a finished STL's scale.
Rear locating lip has 0.3 mm nominal clearance per side; the window recess has
0.2 mm per side. Sand/adjust the recess to suit the actual cut clear sheet.
Battery guides allow roughly 0.8 mm at each pack end in Y and 0.8-1.0 in X.
The side switches now sit in front of the battery layer; see validation.json for clearance.
The pack is retained with padding and a gentle strap, never a tight press fit.
Nut/head shapes and wire spaces are allowances; solder terminals can need more
room than the measured switch body. Dry-fit the assembled switches before wiring.
Small screw pilots are starting sizes, not a guarantee for every filament;
test/tap them carefully. Heat-set insert bore size must match your actual insert.
Use the same printer profile for the test strip and case. Printed fit and
sealing depend on calibration and finishing; no physical fit is certified yet.
