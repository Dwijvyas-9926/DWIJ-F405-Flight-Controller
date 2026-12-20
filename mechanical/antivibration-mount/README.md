# Anti-vibration mount (3D-printed)

![Mount](images/mount_views.png)

The DWIJ-F405 has **no mounting holes**, so this mount holds the PCB by its edges and isolates it from frame vibration with 4 Pixhawk-style rubber dampers.

## Files
| File | Use |
|---|---|
| `stl/DWIJ_F405_tray.stl` | Top plate: holds the PCB (print this) |
| `stl/DWIJ_F405_base.stl` | Bottom plate: bolts or straps to the frame (print this) |
| `stl/damper_hole_test.stl` | **Print first**: finds the right hole size for your damper balls |
| `step/*.step` | Editable solids for Fusion 360 / FreeCAD / SolidWorks |
| `src/mount.py` | Parametric CadQuery source: every size is a variable at the top |

## How it holds the PCB (no holes)
1. **Pocket:** 0.15 mm larger than the PCB on each side, so the board can't slide.
2. **Edge ledge:** the board rests on a 1 mm ledge, clear of the header solder joints.
3. **4 snap hooks:** on the short sides, they click 0.75 mm over the top edge so the board can't lift out. Each hook sits where there are no pads or labels.
4. **Pin-tail gap:** 4 mm under the board (trim the header pins to ≤ 3 mm).
5. **USB-C window:** 14 mm opening in the front wall.
6. **Top fully open:** the walls stop level with the PCB top, so all headers, BOOT, LEDs and labels stay reachable.

## Damping
- **4 dampers on an 88 × 42 mm rectangle centred on the gyro.** A centred, wide pattern means the gyro moves straight up and down on the dampers instead of rocking.
- **Plates:** 100 × 54 mm. Tray about 14 g, base about 12 g.
- **Base plate:** 30.5 mm and 45 mm M3 hole patterns, 2 strap slots, FRONT arrow.
- **Safety tether holes:** run a loose cord or zip-tie loop through both plates in case a damper tears.

## Step 1: Fit-test the dampers
1. Print `damper_hole_test.stl` (about 2 min). The holes run from 4.8 to 6.5 mm; the notch count gives the index (1 notch = 4.8 mm).
2. Push a damper ball's groove into each hole and pick the one that grips firmly without tearing.
3. The default is **5.1 mm**. If you need a different size, set `DAMP_HOLE` in `src/mount.py` and regenerate (step 5).

## Step 2: Print
| Setting | Value |
|---|---|
| Material | **PETG** or ASA. **Not PLA**: the hooks flex about 2.8 %, which cracks PLA |
| Layer height | 0.2 mm |
| Walls | 4 |
| Infill | 40 % |
| Orientation | Flat side down, as exported |
| Supports | None |

## Step 3: Assemble
1. Push the 4 dampers into the base plate.
2. Push the tray onto the dampers (FRONT arrows aligned).
3. Tie the safety tether through the centre holes, leaving it slack.
4. Press the FC straight down into the tray until all 4 hooks click. The board's FRONT arrow must match the tray's.
5. Fix the base to the frame with M3 bolts (30.5 or 45 mm) or a strap.
6. **Leave every wire to the FC slightly slack.** A tight wire carries vibration straight past the dampers.

## Step 4: Test (props off)
In Betaflight Configurator, spin the motors to about 50 % (Motors tab) and watch the gyro traces (Sensors tab). Compare against the board held rigidly.
- **Lower noise:** good.
- **The FC visibly wobbles:** the dampers are too soft for this light board (about 30 g). Use harder balls.
- **No improvement:** the dampers are too stiff. Use the softest balls you can find.

## Step 5: Regenerate after changes
```bash
pip install cadquery
python src/mount.py      # writes STL + STEP to ../generated/
```
Main parameters: `DAMP_HOLE`, `BASE_T` / `BOT_T` (plate thickness = damper groove), `GAP` (plate spacing), `DAMP_X` / `DAMP_Y` (damper pattern), `FIT` (PCB clearance), and the hook sizes.

> Status: the design is checked in CAD with cross-sections. It has **not been printed or tested yet**.
