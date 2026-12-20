<h1 align="center">DWIJ-F405 V1</h1>
<p align="center"><b>A from-scratch STM32F405 Betaflight flight controller: schematic, PCB, firmware target and 3D-printed anti-vibration mount, all in one repository.</b></p>

<p align="center">
<img alt="MCU" src="https://img.shields.io/badge/MCU-STM32F405RGT6-1f4e9c">
<img alt="Gyro" src="https://img.shields.io/badge/Gyro-ICM--42688--P-2a8a5c">
<img alt="Firmware" src="https://img.shields.io/badge/Firmware-Betaflight%202026.12.2-f2a900">
<img alt="EDA" src="https://img.shields.io/badge/EDA-KiCad%2010-314cb6">
<img alt="PCB" src="https://img.shields.io/badge/PCB-2%20layer%2C%2070%C3%9740%20mm-555">
<img alt="Status" src="https://img.shields.io/badge/status-pre--flight%20(V1)-orange">
</p>

<p align="center">
<img src="docs/images/pcb_top.png" width="49%" alt="PCB top">
<img src="docs/images/pcb_bottom.png" width="49%" alt="PCB bottom">
<br><sub>Top and bottom of the real manufacturing Gerbers, rendered from <code>manufacturing/jlcpcb/gerbers</code>. The bottom view is mirrored as seen from below.</sub>
</p>

<p align="center">
<img src="docs/images/render_3d_drone.jpg" width="49%" alt="3D render of the DWIJ-F405 at an angle beside a drone in flight">
<img src="docs/images/render_3d_board.jpg" width="49%" alt="Angled 3D render of the assembled DWIJ-F405">
<br><sub>3D renders of the assembled board, with every part placed from the KiCad layout and the surface taken from the same Gerbers. These are renders, not photographs: no board has been built yet. The drone is the AERONEX airframe model, shown for context and not to scale.</sub>
</p>

> [!IMPORTANT]
> **Project status: design complete, not yet flown.**
> The schematic, PCB (DRC: 0 errors, 0 unconnected), Gerbers, BOM/CPL and the Betaflight target are finished, and every firmware pin was cross-checked against the PCB nets. **No board has been powered on yet.** [`docs/status.md`](docs/status.md) lists exactly what has and hasn't been verified.

---

## Contents
1. [What this board is](#1-what-this-board-is)
2. [Features](#2-features)
3. [How it works: system architecture](#3-how-it-works-system-architecture)
4. [Board layout and pinout](#4-board-layout-and-pinout)
5. [Repository structure](#5-repository-structure)
6. [Step-by-step: from files to a flying quad](#6-step-by-step-from-files-to-a-flying-quad)
7. [Anti-vibration mount](#7-anti-vibration-mount)
8. [Schematic gallery](#8-schematic-gallery)
9. [Design decisions and limitations](#9-design-decisions-and-limitations)
10. [Documentation index](#10-documentation-index)

---

## 1. What this board is

DWIJ-F405 is a flight controller (FC), the "brain" of a drone. It reads the gyro thousands of times a second, works out how the drone is tilting, and tells the four ESCs (motor speed controllers) how fast to spin each motor so the drone stays stable.

The board was designed from a blank schematic to a manufacturable PCB, with these goals:

- **It must work on the first build** (tight budget, no re-spins), so every connection was checked against datasheets and the firmware.
- **It must fly stably** with an ExpressLRS receiver, GPS and EMAX Bullet 35A ESCs.
- **It must stay simple:** 2 layers, hand-solderable headers, and no features V1 doesn't need.

| Spec | Value |
|---|---|
| Processor | **STM32F405RGT6**: ARM Cortex-M4F, 168 MHz, 1 MB flash, 192 KB RAM |
| Gyro + accelerometer | **TDK ICM-42688-P** on SPI1, placed at the exact board centre |
| Barometer | **Infineon DPS368** on I2C1 (address 0x76) |
| Firmware | **Betaflight 2026.12.2**, custom target **`DWIJF405`** |
| Serial ports | **5 UARTs** (GPS, receiver, 3 spare) |
| Motor outputs | **4** (quad-X), DShot / Multishot / PWM |
| Input power | **5 V from an external BEC** (≥ 2 A), or USB-C for setup |
| Board | **70 × 40 mm**, 2-layer, 1.6 mm FR-4, GND pour on both layers |
| Mounting | No holes. A 3D-printed snap-in tray on rubber dampers |

---

## 2. Features

<table>
<tr><td width="50%" valign="top">

**🧠 Flight processing**
- STM32F405 at 168 MHz, the same MCU used in many commercial F4 FCs
- 8 MHz crystal for an accurate USB clock and loop timing
- Betaflight target written for this exact board (no borrowed target)

**🎯 Sensors**
- ICM-42688-P gyro/accel at the board centre, the lowest-noise position
- Separate low-noise **TPS7A2033** regulator just for the sensors
- DPS368 barometer for altitude hold and GPS Rescue

**🔌 Connectivity**
- USB-C (ESD-protected) for Betaflight Configurator and flashing
- UART2 for the **ExpressLRS/CRSF** receiver
- UART1 for **GPS** (GPS Rescue ready)
- UART3/4/5 spare, for VTX control, telemetry or MSP

</td><td width="50%" valign="top">

**⚡ Power**
- 5 V BEC input with TVS surge protection
- Diode-OR of BEC and USB: neither can back-feed the other
- 1 A AP7361C main 3.3 V regulator
- Test points on every rail: 5V, VSYS, 3V3, 3V3S, GND

**🛠️ Practical features**
- Battery voltage sensing (20k/1k divider, up to 6S)
- Buzzer driver (AO3400A MOSFET) for "lost model" alarms
- WS2812 LED strip output
- Status LEDs (L0, L1, PWR) and a BOOT button for USB DFU recovery
- Every external connection on 2.54 mm headers, clearly labelled on the silkscreen

**🧲 Vibration isolation**
- Printed tray holds the PCB without holes
- 4 rubber damper balls (Pixhawk style) decouple it from the frame

</td></tr>
</table>

---

## 3. How it works: system architecture

![System block diagram](docs/images/block_diagram.png)

**Signal flow, step by step:**
1. **Power in.** The BEC supplies 5 V through J201. After the protection diode it becomes **VSYS**, and two regulators turn VSYS into **+3V3** (MCU) and **+3V3_SENS** (sensors only).
2. **Sensing.** The ICM-42688-P sends rotation and acceleration over **SPI1**, and raises **INT (PC15)** each time a new sample is ready. The DPS368 sends pressure over **I2C1**.
3. **Pilot input.** The ELRS receiver streams stick positions over **UART2** using the CRSF protocol.
4. **Control loop.** Betaflight's PID loop combines the gyro data with the stick commands and computes the 4 motor outputs.
5. **Motor output.** Timers on **PC9, PC8, PB15 and PA8** send DShot or Multishot signals to the 4 ESCs, which drive the motors.
6. **Extras.** GPS position on **UART1**, battery voltage on **ADC PC4**, buzzer on **PB9**, LED strip on **PB1**.

### Power tree

![Power tree](docs/images/power_tree.png)

> [!WARNING]
> **J201 takes regulated 5 V only.** Never connect a LiPo to it. The 5 V header pins (receiver, GPS, buzzer, LED strip) are **unpowered on USB alone**. Plug in the battery (props off) to test them.

More detail: [`docs/hardware-overview.md`](docs/hardware-overview.md).

---

## 4. Board layout and pinout

![Pin map](docs/images/pin_map.png)

All headers are 2.54 mm. **Pin 1 is the square pad**. The silkscreen next to each header names every pin.

| Header | Function | Pin 1 → last |
|---|---|---|
| **J201** | 5 V power input from the BEC | 5Vin · G |
| **J801** | Battery voltage sense | VBAT · G |
| **J501** | UART2: **ELRS receiver** | 5V · G · TX2 · RX2 |
| **J502** | UART1: **GPS** | 5V · G · TX1 · RX1 |
| **J503 / J504 / J505** | UART3 / UART4 / UART5 (spare) | 5V · G · TX · RX |
| **J601–J604** | Motor 1–4 signal | M · G |
| **J802** | Buzzer | BZ+ · BZ− |
| **J803** | WS2812 LED strip | 5V · G · LED |
| **J701** | USB-C | Configurator, DFU |
| **SW101** | BOOT button | hold while plugging in USB to enter DFU |

The full pin-by-pin tables, with MCU pins, are in [`docs/pinout.md`](docs/pinout.md).

---

## 5. Repository structure

```
DWIJ-F405/
├── README.md                     ← you are here
├── CHANGELOG.md                  version history
├── hardware/
│   ├── kicad/                    KiCad 10 project: 9 schematic sheets, PCB, local footprint libs
│   ├── schematic/                DWIJ-F405_V1_schematic.pdf (read-only, all sheets)
│   ├── bom/                      Full BOM with LCSC part numbers + MCU pin allocation
│   └── reports/                  ERC report
├── manufacturing/jlcpcb/         Gerbers (zip + loose), drill, BOM_JLC.csv, CPL_JLC.csv, ordering guide
├── firmware/                     Betaflight target config.h, ready-to-flash .hex, setup guide
├── mechanical/antivibration-mount/
│   ├── stl/                      Print-ready parts (tray, base, damper test coupon)
│   ├── step/                     Editable CAD (Fusion 360 / FreeCAD / SolidWorks)
│   ├── src/mount.py              Parametric CadQuery source: change a number, regenerate
│   └── images/                   Renders
├── docs/
│   ├── hardware-overview.md      Every circuit block explained
│   ├── pinout.md                 Every connector and MCU pin
│   ├── wiring.md                 Connecting BEC, ESCs, receiver, GPS, buzzer
│   ├── bring-up.md               First power-on checklist
│   ├── status.md                 Verified vs open items, known V1 limitations
│   ├── images/                   All README/doc images (renders, diagrams, schematic pages)
│   ├── guides/                   Full illustrated HTML guides (open in a browser)
│   └── design-notes/             Engineering notes written during the design
└── tools/                        Scripts that regenerate the images in docs/images
```

---

## 6. Step-by-step: from files to a flying quad

### Step 1: Explore or edit the design
1. Install **KiCad 10** (free): https://www.kicad.org/download/
2. Open `hardware/kicad/fc_v1.kicad_pro`.
3. The schematic opens on the overview sheet. Double-click a sheet box to open it (MCU, Power, IMU, Barometer, UARTs, Motors, USB, Aux).
4. Open the PCB editor to see the layout. Press **B** to refill the GND pours.

→ Details: [`hardware/README.md`](hardware/README.md)

### Step 2: Order the boards (JLCPCB)
1. Upload `manufacturing/jlcpcb/DWIJ-F405_V1_gerbers_JLC.zip` at jlcpcb.com. The board shows as 70 × 40 mm, 2 layers.
2. Turn on **PCB Assembly → Economic, top side**.
3. Upload `BOM_JLC.csv` and `CPL_JLC.csv`.
4. Check the part orientations in the placement preview. The CPL rotations have already been checked.

→ The full walkthrough, with every setting: [`manufacturing/jlcpcb/README.md`](manufacturing/jlcpcb/README.md)

### Step 3: Finish the board by hand
JLC places the SMD parts. You solder the **2.54 mm headers** you need (J201, J801, J501, J502, J601–J604, plus any others). Trim the pin tails to **≤ 3 mm** so they fit in the mount.

### Step 4: First power-on (no motors, no props)
Follow [`docs/bring-up.md`](docs/bring-up.md) in order:
1. Check for shorts between 5 V/3V3 and GND with a multimeter.
2. Power from USB: the PWR LED lights, 3V3 reads 3.3 V.
3. Hold BOOT, plug in USB: the board appears as **STM32 BOOTLOADER** (DFU).
4. Then power from the BEC and check the 5 V header pins.

### Step 5: Flash Betaflight
1. Install **Betaflight Configurator**.
2. Hold **BOOT**, plug in USB, release.
3. Open Firmware Flasher → **Load Firmware [Local]** → `firmware/betaflight_2026.12.2_STM32F405_DWIJF405.hex` → Flash.

> [!CAUTION]
> Do not flash the stock MATEKF405TE firmware. This board's LEDs and peripherals differ.

→ [`firmware/README.md`](firmware/README.md) (flashing, the CLI setup script, gyro alignment)

### Step 6: Wire it into the drone

![Wiring diagram](docs/images/wiring_diagram.png)

→ [`docs/wiring.md`](docs/wiring.md)

### Step 7: Mount, configure and test
1. Print the mount and snap the FC in (section 7 below).
2. In Configurator: set up the Ports, Receiver and Motor protocol, then check the board orientation in the **Setup** tab.
3. **Props off:** check the motor order and direction in the **Motors** tab.
4. **Props off:** spin to about 50 % and check the gyro noise in the **Sensors** tab.
5. Do a first hover in an open area with a low rate profile.

---

## 7. Anti-vibration mount

![Mount renders](mechanical/antivibration-mount/images/mount_views.png)

The PCB has no mounting holes, so the mount holds it by its edges:

| Part | What it does |
|---|---|
| **Tray** (top plate) | A pocket 0.15 mm larger than the PCB, a 1 mm edge ledge, **4 snap hooks** over the top edge, a 4 mm gap for header pin tails, and a USB-C window |
| **Rubber dampers** | 4 Pixhawk-style balls on an 88 × 42 mm pattern centred on the gyro |
| **Base plate** | 30.5 mm and 45 mm M3 frame patterns, strap slots, safety-tether holes |
| **Test coupon** | Holes from 4.8 to 6.5 mm, to find the right fit for your damper balls before printing the big parts |

**Print:** PETG or ASA, 0.2 mm layers, 4 walls, 40 % infill, no supports. Not PLA: the snap hooks need PETG's flexibility.
**Assemble:** dampers into the base → tray onto the dampers → tether loop → press the FC in until all 4 hooks click. The FRONT arrows must all point the same way.

GitHub shows the `.stl` files as interactive 3D models: open [`mechanical/antivibration-mount/stl/`](mechanical/antivibration-mount/stl/).
→ [`mechanical/antivibration-mount/README.md`](mechanical/antivibration-mount/README.md)

---

## 8. Schematic gallery

Click any sheet to open it full size. The full PDF is [`hardware/schematic/DWIJ-F405_V1_schematic.pdf`](hardware/schematic/DWIJ-F405_V1_schematic.pdf).

| | | |
|:-:|:-:|:-:|
| [<img src="docs/images/schematic/02_mcu_core.png" width="260">](docs/images/schematic/02_mcu_core.png)<br>**MCU core** | [<img src="docs/images/schematic/03_power.png" width="260">](docs/images/schematic/03_power.png)<br>**Power** | [<img src="docs/images/schematic/04_imu.png" width="260">](docs/images/schematic/04_imu.png)<br>**IMU** |
| [<img src="docs/images/schematic/05_barometer.png" width="260">](docs/images/schematic/05_barometer.png)<br>**Barometer** | [<img src="docs/images/schematic/06_uarts.png" width="260">](docs/images/schematic/06_uarts.png)<br>**UARTs** | [<img src="docs/images/schematic/07_motors.png" width="260">](docs/images/schematic/07_motors.png)<br>**Motors** |
| [<img src="docs/images/schematic/08_usb.png" width="260">](docs/images/schematic/08_usb.png)<br>**USB-C** | [<img src="docs/images/schematic/09_aux_battery.png" width="260">](docs/images/schematic/09_aux_battery.png)<br>**Aux & battery** | [<img src="docs/images/schematic/01_overview.png" width="260">](docs/images/schematic/01_overview.png)<br>**Overview** |

---

## 9. Design decisions and limitations

| Decision | Why | Trade-off |
|---|---|---|
| 2-layer, 70 × 40 mm | Cheap, easy to inspect and rework | More gyro-noise risk than 4-layer, so the GND pours, sensor LDO and soft mount make up for it |
| Through-hole headers | Hand-solderable, sturdy | Larger and heavier than solder pads |
| No mounting holes | More routing room on a 2-layer board | Needs the printed tray |
| No SWD, OSD, flash or compass | Keep V1 simple | Recovery only through USB DFU, no blackbox logging |
| Custom `DWIJF405` target | LEDs moved off the SWD pins, peripherals removed | Must be built from `config.h`, not taken from a stock target |

Known V1 limitations (no reverse-polarity protection on 5 V in, LED strip ≤ 4 LEDs, barometer hand-soldered, and others) are listed in [`docs/status.md`](docs/status.md).

---

## 10. Documentation index

| Document | Contents |
|---|---|
| [`docs/hardware-overview.md`](docs/hardware-overview.md) | Every circuit block and why each part was chosen |
| [`docs/pinout.md`](docs/pinout.md) | Connector pinouts and the full MCU pin allocation |
| [`docs/wiring.md`](docs/wiring.md) | Connecting the FC to a quad |
| [`docs/bring-up.md`](docs/bring-up.md) | Safe first power-on and test sequence |
| [`docs/status.md`](docs/status.md) | Verification status, open items, known limitations |
| [`hardware/README.md`](hardware/README.md) | Working with the KiCad project |
| [`manufacturing/jlcpcb/README.md`](manufacturing/jlcpcb/README.md) | Ordering from JLCPCB, step by step |
| [`firmware/README.md`](firmware/README.md) | Flashing and configuring Betaflight |
| [`mechanical/antivibration-mount/README.md`](mechanical/antivibration-mount/README.md) | Printing and assembling the mount |
| [`docs/guides/`](docs/guides/) | Full illustrated HTML guides (download and open in a browser) |
| [`docs/design-notes/`](docs/design-notes/) | Original engineering review, power budget, risk register |

---

<p align="center"><b>DWIJ-F405 V1</b> · KiCad 10 · Betaflight · JLCPCB</p>
