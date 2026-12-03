# BoatSpeed v2 user manual

**Prototype edition - December 2, 2026**

BoatSpeed v2 helps you compare your heading with a close-hauled reference, read compass heading and GPS speed over ground, and view an estimated no-go zone (NGZ). It is intended for the current ILCA/Laser prototype.

**About the pictures:** these are software-rendered screen illustrations using the current display code and sample readings. They are not photographs or captures from the actual TFT. Physical font rasterization, brightness, viewing angle, and reflections can differ. The implemented screen resolution is 480 x 320 in landscape.

## 1. Quick start and controls

1. Power the assembled device using its established supply arrangement. Keep Ref released during power-on or reset.
2. Check that the compass number responds as the device turns. GPS speed can remain unavailable until the receiver gets a fix outdoors.
3. Press **Port** or **Starboard** to select your current tack. The device does not detect a tack automatically.
4. Sail settled close-hauled. **Briefly press and release Ref**, holding it for less than one second.
5. Look for **REF SAVED** with the stored heading. At the capture heading, the large number should be near zero and the status should be **STEADY**.
6. Hold **Ref for one second** to open the NGZ view. Hold it again to return to the large-number view.

| Control | Action |
| --- | --- |
| Port | Select the Port reference; keep any heading already saved for that tack. |
| Starboard | Select the Starboard reference; keep any heading already saved for that tack. |
| Ref - short tap and release | Save the current compass heading for the selected tack, then update the wind estimate. |
| Ref - hold one second | Change views once, without saving or resetting a reference. |

**Ref saves on release.** Holding it beyond one second chooses the view action instead. Releasing after that hold does not also save. If no tack is selected or no recent compass reading is available, a reference cannot be saved.

<!-- pagebreak -->

## 2. Read the large-number screen

![Large-number view: Port, lifted 8 degrees; software-rendered illustration](images/screen-large-lifted.png)

In this example, the saved Port heading is 146 degrees and the current heading is 154 degrees. The 8-degree change is classified as LIFTED after it persists.

- **Large left number:** absolute heading change from the selected tack's saved reference, rounded to whole degrees. The label supplies the direction; a minus sign is not needed.
- **Port / Starboard:** the tack you selected with the button, not a detected tack.
- **LIFTED / HEADED:** the interpretation of the heading change for that tack. Green means LIFTED; red means HEADED. STEADY and SHIFT PENDING are explained next.
- **COMPASS HDG M:** current sensor-derived compass heading. M denotes the magnetic convention, not GPS course or a true-north correction.
- **SOG kn:** GPS speed over ground in knots. It is not speed through the water; current can make those different.
- **REF SAVED 146 M:** the heading stored for the selected tack. This is confirmation of a saved reference, not the current heading.

Compass and SOG numbers use matching enlarged, emboldened type. Only fields whose displayed content changes are transferred to the screen. The large shift value has no decimal place; SOG has one.

The software currently computes compass angle directly from the sensor's X/Y readings. Installed-axis alignment, magnetic calibration, and heel compensation have not been implemented, so absolute-heading accuracy is not established by the displayed M label.

<!-- pagebreak -->

## 3. Understand shifts and use the references

![Immediately after a reference capture: zero change and STEADY; software-rendered illustration](images/screen-steady.png)

| Status | Meaning |
| --- | --- |
| STEADY | The current heading is within the inclusive -5 to +5 degree band around the saved reference. |
| SHIFT PENDING | A change is outside that band, but has not yet persisted in the same direction for two seconds. |
| LIFTED | The tack-adjusted change is greater than +5 degrees and has persisted for two seconds. |
| HEADED | The tack-adjusted change is less than -5 degrees and has persisted for two seconds. |

Returning inside the band cancels a pending shift immediately. Reversing direction starts a new two-second wait. This filters short excursions; it does not average compass readings. Classification uses the fractional angle, even though the large number is rounded: a displayed 5 can be pending if the underlying angle is slightly greater than 5.

**STEADY does not mean "no reference."** Older screen wording said ON REFERENCE. Serial diagnostics still use that older wording.

### During sailing and after a tack

A heading change can come from steering or other effects as well as a wind shift. The device has no wind sensor. Interpret it as a wind-shift aid while sailing settled close-hauled, rather than assuming every turn proves a lift or header.

After tacking, press the new tack button. If that tack has no saved reference, settle close-hauled and tap/release Ref. If it already has a reference, the device reuses it until you save another. References captured under different wind conditions are not automatically reconciled.

Saving a new reference resets the displayed comparison to your new baseline and replaces that tack's old heading. It also updates the global estimated wind. Changing views does neither. Both tack references are lost on restart.

<!-- pagebreak -->

## 4. Use the estimated no-go-zone view

![NGZ view: starboard heading 038, saved reference 030, wind estimate 070; software-rendered illustration](images/screen-ngz-headed.png)

Hold Ref for one second to enter or leave this view. The right side keeps the tack, headed/lifted status, compass, SOG, and reference. The left side replaces the large number with the diagram and a smaller shift reading.

- **EST. NGZ:** this is an estimate, not wind-sensor data.
- **WIND FROM:** the estimated bearing from which the wind comes. The arrow points down the screen because the diagram is wind-up, not north-up.
- **Grey wedge:** the estimated no-go zone, initially 80 degrees wide.
- **Solid edge:** the most recently saved close-hauled heading. **Dashed edge:** the inferred boundary for the other tack.
- **Green boat:** your live compass direction relative to the estimated wind. Its color identifies the boat; it does not mean that its current course is good or lifted.
- **SHIFT:** comparison with the selected tack's own saved reference. It shows -- if that reference is missing.

### What the 40-degree assumption means

A Ref tap says, "I am settled close-hauled now." The firmware assumes the bow is 40 degrees from the wind: on Starboard it adds 40 to the saved heading; on Port it subtracts 40. Bearings wrap across 000 degrees.

Saving 030 on Starboard estimates wind FROM 070 and boundaries at 030 and 110. Steering to 038 moves the boat icon toward the wedge but leaves WIND FROM at 070. This example therefore shows an 8-degree header.

Only a successful new reference save changes estimated wind. Selecting another tack keeps the estimate; a new reference on either tack replaces it. You need only one reference for this estimate, though headed/lifted comparisons still need a reference for each selected tack. The 40-degree assumption is a code setting, not a menu control.

<!-- pagebreak -->

## 5. Startup, missing data, and saved references

![Before selecting a tack, left; after selecting Port without saving, right; software-rendered illustrations](images/screen-setup-pair.png)

**SELECT TACK:** press Port or Starboard. Do this before a short Ref tap. In the right-hand picture, **PRESS REF** and **REF NOT SAVED** mean Port is selected but its baseline has not been captured. Settle close-hauled, then tap/release Ref.

A successful save needs a compass reading less than one second old. If Ref does not save, confirm the selected tack, check for COMPASS LOST, and distinguish a short tap from a one-second view-switch hold. A rejected tap leaves any previous reference unchanged. Serial output explains the rejection.

### GPS messages replace the speed number

| Message | Meaning and next check |
| --- | --- |
| GPS: NO DATA | No recent serial bytes. Check FW10 power, common ground, and TX to D6. |
| GPS: CHECK LINK | Recent bytes have not produced a usable recent NMEA link. Allow baud scanning; check Serial if it persists. |
| GPS: WAIT FIX | Recent valid NMEA data is arriving, but a fresh usable position/speed pair is unavailable. Try an open sky outdoors. |

A numeric 0.0 is valid speed, not missing GPS data. At rest, small reported speeds can occur. Speed clears when the required GPS fields are at least three seconds old; serial activity alone does not keep an old speed valid. Detection tries five serial speeds for five seconds each, so first detection may take several seconds before any satellite-fix wait.

### Missing compass or wind estimate

COMPASS LOST hides the current heading and large shift; GPS may continue to work. In NGZ view, an existing wind estimate remains, but the boat icon is hidden without current heading. If there has been no successful reference save since startup, the NGZ view instead shows instructions to select a tack and tap Ref while close-hauled.

After restart, tack selection, both references, wind estimate, and selected view are reset. The device starts in the large-number view. Saving a reference is temporary for the current powered session.

<!-- pagebreak -->

## 6. Troubleshooting, limits, and maintenance

| Symptom | What to check |
| --- | --- |
| Screen flickers or resets when wires move | Power and ground continuity, loose jumpers, and connectors. The observed bench flicker stopped after wiring was corrected. |
| Ref changes the view rather than saving | Use a brief tap/release under one second; a hold deliberately selects the other action. |
| Ref does nothing | Select a tack, check for a current compass heading, then inspect the switch and Serial diagnostics. |
| A new tack shows no reference | Each tack stores its own heading. Select it and save when settled close-hauled. |
| Large number changes while steering | It compares headings, not a direct wind measurement. This behavior is expected. |
| Compass never starts after a wiring correction | Correct power/connections and reset with Ref released. Failed startup identification is not retried automatically. |
| Upload cannot connect | Close Serial watchers, release Ref, and follow the developer setup guide. |

### Current prototype limits

There is no tilt compensation, installed-axis offset correction, magnetic calibration routine, destination/mark tracking, automatic tack selection, or measured wind input. Heel, magnetic interference, and an unsuitable close-hauled assumption can affect the interpretation. The device does not calculate a shortest route to a buoy or give an automatic tack recommendation.

The NGZ describes an assumed sailing-angle envelope; the precise point where this particular boat can sustain useful close-hauled performance has not been measured by this firmware. The diagrams and bench software checks do not validate on-water performance.

The enclosure CAD includes a POWER button position, but the firmware handles only three control buttons. Power switching, battery charging, final connector installation, waterproofing, and hardware fit must be checked in the actual assembly. No runtime or waterproof rating is established by this manual.

### Updating firmware and documentation

Keep the same board target and close the serial monitor before uploading. Firmware updates/reset lose session references. Build and upload commands are in [development setup](development-setup.md); current connections are in [wiring](gps-connection.md). For the estimation model, see [NGZ explanation](ngz-view.md).

To read this manual in VS Code, open Markdown Preview with Ctrl+Shift+V. A [printable PDF](../output/pdf/BoatSpeed-v2-user-manual.pdf) accompanies this edition. [Manual maintenance](manual-maintenance.md) explains how the illustrations and PDF are regenerated after code changes.

This edition was checked against the source files listed in the [screen source manifest](images/screen-manifest.json). The newest NGZ implementation has software checks; physical-device and on-water checks remain separate from this documentation review.
