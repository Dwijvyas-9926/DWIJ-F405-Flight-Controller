# Ordering from JLCPCB

| File | Use |
|---|---|
| `DWIJ-F405_V1_gerbers_JLC.zip` | **Upload this** for the PCB (all copper, mask, silk, paste, outline layers and the drill file) |
| `gerbers/` | The same files unzipped, for viewing in any Gerber viewer |
| `BOM_JLC.csv` | Bill of materials in JLC format (Comment, Designator, Footprint, LCSC Part #) |
| `CPL_JLC.csv` | Pick-and-place file (Designator, Mid X, Mid Y, Layer, Rotation); the rotations are already corrected |

## Gerber export settings used (KiCad 10)
- **Plot:** F.Cu, B.Cu, F/B.Paste, F/B.Silkscreen, F/B.Mask, Edge.Cuts
- Use Protel filename extensions ✔ · Subtract soldermask from silkscreen ✔ · X2 format ✘ · netlist attributes ✘
- **Drill:** Excellon, millimetres, decimal format, PTH and NPTH in **one file**, absolute origin

Drill summary: 162 × 0.3 mm vias, 37 × 1.0 mm header holes, 4 plated USB-C shell slots (0.6 mm), 2 × 0.65 mm NPTH USB-C pegs.

## Step by step

### 1. PCB
1. jlcpcb.com → **Order now** → **Add gerber file** → `DWIJ-F405_V1_gerbers_JLC.zip`.
2. Check it detects **2 layers, 70 × 40 mm**.
3. Settings: FR-4, **1.6 mm**, any colour (green is cheapest), HASL lead-free or ENIG, 1 oz copper.
4. Quantity: 5 (the minimum).

### 2. Assembly
1. Turn on **PCB Assembly** → **Economic** → assemble the **top side**, quantity **2**.
2. Confirm Parts Placement → **Yes**.
3. Upload `BOM_JLC.csv` and `CPL_JLC.csv`.

### 3. Parts check
1. Every line should match its LCSC number.
2. **U401 (DPS368)** is listed as *Standard PCBA only*. Choose **"Do not place"**. Switching the whole order to Standard adds about $25 setup and edge rails. Hand-solder U401 later, or fly without the barometer.
3. Through-hole headers aren't in the BOM. You solder them yourself.

### 4. Placement preview (important)
Check each part's **pin-1 marker** in the preview against the silkscreen:
- The pink dot on ICs = JLC's pin 1. It must sit on the board's pin-1 dot or triangle.
- On diodes and LEDs, the pink "−" marks the **cathode**.
- The CPL already contains the corrected rotations (U101, U201, U202, Q801 and U701 were fixed during the review). If the preview looks wrong, rotate the part there and note the change.

### 5. Order
Check the quote still says **Economic** PCBA, then pay. The extended-part feeder fee is about $3 per unique extended part.

## Hand assembly after delivery
- [ ] 2.54 mm headers for the ports you need: J201, J801, J501, J502, J601–J604 (and J503–J505, J802, J803 if used)
- [ ] U401 DPS368 (optional, hot air)
- [ ] Trim the pin tails to **≤ 3 mm** so the board fits the mount
- [ ] Clean flux, inspect, then follow [`../../docs/bring-up.md`](../../docs/bring-up.md)
