# Estimated no-go-zone view

Reviewed December 2, 2026. For the operating walkthrough, see the [user manual](user-manual.md).

![Software-rendered NGZ example; sample data, not a device capture](images/screen-ngz-headed.png)

This illustration uses the current display code with a software drawing adapter. It is not a photo of the physical TFT.

## Controls

- Select Port or Starboard as usual.
- Settle close-hauled, then **tap and release Ref** to save the current heading. Saving now happens on release, so a long hold does not accidentally save.
- **Hold Ref for one second** to switch between the large-number screen and the NGZ screen. Keep the device powered during this operation; Ref is on D3/GPIO0 and must still be released during reset/startup.
- A long hold toggles once, even if you keep holding. It does not alter references or reset shift detection.

## What is estimated

`kCloseHauledAngleDegrees` in `src/main.cpp` is initially 40 degrees. This is a configurable assumption, not a measurement of the boat's actual sailing angle. Changing it requires rebuilding/uploading.

When a Ref tap is accepted:

- Starboard: estimated wind-from bearing = saved heading + 40 degrees.
- Port: estimated wind-from bearing = saved heading - 40 degrees.
- Bearings wrap into 0 to less than 360 degrees.

For example, saving 030 degrees on starboard gives estimated wind FROM 070 degrees, with no-go boundaries at 030 and 110 degrees. Saving 350 degrees on starboard gives wind FROM 030 degrees, rather than 390 degrees.

Only a successful Ref save changes this estimate. Steering or selecting another tack does not change it. The most recently saved reference supplies the global wind estimate; both tacks do not have to be captured. The existing headed/lifted comparison still uses the saved reference for the selected tack.

This assumes comparable close-hauled sailing angles. Wind changes between saves, steering, heel, and compass errors limit accuracy. This is not a wind sensor or automatic tack recommendation.

## Graphic

- Left side replaces the giant shift number in NGZ view. Right-side tack, shift status, compass heading, SOG, and saved reference remain.
- EST. NGZ identifies the estimate. The wind-up view keeps estimated wind at the top, with an arrow showing wind coming toward the boat.
- Grey triangle: estimated no-go zone, initially 80 degrees wide.
- Solid boundary: last saved close-hauled heading. Dashed boundary: inferred opposite-tack boundary.
- Green boat: live compass direction relative to the fixed wind estimate. The graphic rotates the boat as you steer; it does not move the estimated wind to follow your bow.
- Footer: current shift from the selected tack's saved reference. A missing selected-tack reference shows --.
- No wind estimate: instructions to select a tack and tap Ref when close-hauled.
- Missing compass heading: hide the boat and show COMPASS LOST; the saved estimate remains.

References, wind estimate, and view selection are kept in RAM and reset after power-off/restart.

## First device check

1. Upload, select a tack, and tap/release Ref. Check REF SAVED and near-zero shift.
2. Hold Ref for at least one second. Check that NGZ view appears without changing REF SAVED.
3. Rotate the module: the boat should rotate in the diagram, while WIND FROM stays fixed.
4. Tap/release Ref at the new close-hauled test orientation. WIND FROM and the solid boundary should update.
5. Hold Ref again to return to the large shift number. A continued hold must not keep toggling.

Build and host checks cover port/starboard signs, bearing wrap, rejected saves, hold-versus-tap behavior, graphic bounds, missing estimates/headings, and changed-field rendering. Hardware behavior still needs these checks on the actual device.

## Screen wording and validity

STEADY means the current heading is within the inclusive +/-5 degree band around the selected tack's reference. It does not mean no reference exists. REF SAVED confirms the selected tack's stored heading. A reference for the other tack is kept separately; selecting it does not capture a new one. A successful save needs a selected tack and a compass reading less than one second old.

NGZ wind bearings and compass headings use the sensor-derived magnetic convention marked M. There is no magnetic-declination correction, installed-axis offset, calibration routine, or tilt compensation in this firmware. The estimate is not a direct observation of wind or a validated upwind performance model.
