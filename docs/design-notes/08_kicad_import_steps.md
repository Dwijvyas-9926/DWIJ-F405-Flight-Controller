# DWIJ-F405 V1 — KiCad project (verified package)

## What is in this folder
| Item | What it is |
|---|---|
| `fc_v1.kicad_pro` | Open this. Project file with JLCPCB design rules and net classes already set |
| `fc_v1.kicad_sch` + 8 sheets | Wired schematic (mcu_core, power, imu, baro, uart, motors, usb_debug, aux) |
| `fc_v1.kicad_pcb` | Empty board: 70 x 40 mm outline, 2 layers, 1.6 mm, no mounting holes |
| `footprints/`, `fp-lib-table` | Every footprint the design uses, bundled as libraries named `DWIJ_*` so KiCad always uses these verified copies, never a newer KiCad library version |
| `fc_v1.kicad_sym`, `sym-lib-table` | Project symbols (ICM-42688-P, DPS310/368, TPS7A2033) |
| `docs/` | BOM with LCSC numbers, pin map, power tree, risks, final audit, schematic PDF |
| `firmware/` | Betaflight target `config.h` + compiled `.hex` (DWIJF405) |

## Verification done on this exact package
- Netlist exported from this folder is identical to the audited netlist (78 nets, 85 parts).
- All 85 parts: footprint loads from the bundled `footprints/` folder, every symbol pin has a matching pad, no pad left without a net.
- 45 scripted rule checks: 0 errors (6 cosmetic net-name warnings, see `docs/erc_report.txt`).
- Pin map vs ST data, sensors vs datasheets, SPICE (VBAT divider, I2C rise time, beeper flyback), crystal margin, regulator heat: see `docs/06_final_audit.md`.
- Board file loads and plots in KiCad.

Not yet verified (needs your layout): PCB DRC, placement, routing, gyro orientation (`GYRO_1_ALIGN`).

---

## Step by step

### 0. Install
Install the latest stable KiCad (9.x or newer) from kicad.org. On first launch choose
**"Copy default global symbol/footprint library table (recommended)"**.

### 1. Open the project
1. Unzip this folder somewhere with a short path (e.g. `D:\DWIJ-F405_V1_KiCad`).
2. Double-click `fc_v1.kicad_pro`. If KiCad offers to upgrade the file format, click **Yes / Save**.

### 2. Check the schematic (5 min)
1. Open **Schematic Editor**. Click each sheet block to see the 8 sheets.
2. **Inspect → Electrical Rules Checker → Run ERC.**
   Expected: 0 errors. Warnings like *"symbol doesn't match copy in library"* are harmless (the symbols are stored inside the schematic).
   Any **error** → screenshot it to Claude before continuing.
3. Do **NOT** run *Annotate* (references are fixed and match the BOM/firmware docs).
   Do **NOT** run *Update Symbols from Library*.

### 3. Check footprints (2 min)
**Tools → Assign Footprints.** Every row already has a footprint. Do not change any. Close.

### 4. Bring parts into the PCB
1. Open **PCB Editor**. You will see the 70 x 40 mm outline.
2. **Tools → Update PCB from Schematic (F8) → Update PCB.** Expect 85 footprints, 0 errors.
3. All parts appear in a pile with thin ratsnest lines showing what connects to what.

### 5. Confirm board setup (already done — just look)
**File → Board Setup:**
- Physical Stackup: 2 copper layers, 1.6 mm.
- Design Rules → Constraints: track 0.15 mm, clearance 0.15 mm, via 0.6/0.3 mm, copper-to-edge 0.3 mm (inside JLCPCB standard limits).
- Net Classes: `Power` 0.5 mm tracks (GND, +3V3, +3V3_SENS, VSYS, VIN_5V, VBUS), `VBAT_sense` 0.3 mm with 0.3 mm clearance.

### 6. Place parts (this is your design work)
Order of placement:
1. **U101 STM32** near the centre.
2. **Y101 crystal + C112/C113** within ~5 mm of STM32 pins 5/6, short equal traces, nothing else routed underneath.
3. **Decoupling caps** C101–C105 each next to its VDD pin; C107/C108 (VCAP) right at pins 31/47; FB101 + C109/C110 at VDDA pin 13.
4. **U301 IMU** near board centre, flat, away from the regulators and the crystal; note its pin-1 direction (you will set `GYRO_1_ALIGN` from it).
5. **U401 baro** away from LEDs (light) and the USB connector; leave room for a foam cover.
6. **Power**: J201 (5 V in), D201, D202/D203, U201, U202 grouped on one side; U202 + C207/C208 close to the IMU.
7. **J701 USB-C** on a board edge, its front flush with the edge; U701 right behind it.
8. **Headers** on the edges: motors J601–J604 toward the corners, UART J501–J505 along the long edges, J801 VBAT and J802 buzzer.
9. LEDs D204/D802/D803 where you can see them; SW101 BOOT reachable.

**Stop here and send a screenshot of the placement to Claude for review before routing.**

### 7. Route
- Ground: fill both layers with a GND zone (**Place → Add Filled Zone**, net GND), add stitching vias around the board.
- Route Power class first, then SPI1 (IMU) short and direct, then I2C, USB D+/D− as a short parallel pair, then UARTs/motors.
- Press **B** to refill zones.

### 8. DRC
**Inspect → Design Rules Checker → Run DRC.** Must be 0 errors and 0 unconnected items.

### 9. Make files for JLCPCB
Easiest: **Plugin and Content Manager → install "Fabrication Toolkit"** → click its toolbar button.
It writes the Gerber zip, BOM and CPL using the `LCSC` field already on every part.
(Manual alternative: File → Fabrication Outputs → Gerbers + Drill, JLCPCB layer set.)

## Before ordering — two checks
1. **Baro footprint (U401)**: uses KiCad's `Bosch_LGA-8_2x2.5mm_P0.65mm_ClockwisePinNumbering` (same land pattern as BMP280/SPL06, used by the iNav reference baro board). Open the DPS368 datasheet "Pin configuration (top view)" figure and confirm pad 1 / numbering direction match the footprint in the Footprint Editor.
2. **USB-C (J701)** and **SW101**: confirm the LCSC part you order is exactly HRO TYPE-C-31-M-12 (C165948) and a 4.2 x 3.2 mm TL3342-size switch.
