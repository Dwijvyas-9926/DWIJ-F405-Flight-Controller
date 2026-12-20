# Verification status and known limitations

_Last updated: 20 Dec 2026_

## ✅ Verified (design stage)

| Item | How it was checked |
|---|---|
| Schematic connectivity | KiCad netlist compared with the design table pin for pin: 0 differences |
| Firmware ↔ PCB pins | All 26 pins in `firmware/config.h` matched against the PCB nets (motors, 5 UARTs, SPI1, gyro CS/INT, I2C1, LEDs, beeper, LED strip, VBAT) |
| PCB DRC | KiCad 10 DRC: **0 errors, 0 unconnected items**. 4 harmless warnings (J701 silk at the board edge ×2, U301 library footprint mismatch, U401 silk over a pad) |
| ICM-42688-P pinout | Checked against the TDK datasheet |
| AP7361C-33E pinout | SOT-223: 1 IN, 2 GND/tab, 3 OUT (the **-E** variant, LCSC C500795) |
| Decoupling | Every capacitor within 1.5–3.3 mm of its pin |
| IMU placement | At the board centre, with only IMU nets underneath |
| Crystal routing | About 7 mm traces, top layer |
| USB | D+/D− about 20 mm, no vias; connector flush with the edge |
| Board outline | Gerber edge exactly 70.0 × 40.0 mm |
| JLC BOM | All parts matched to LCSC numbers |
| JLC placement | Every part's rotation checked in JLC's placement viewer and corrected in the CPL (U101, U201, U202, Q801, U701 fixed) |
| Firmware build | `DWIJF405` target compiles with 0 errors / 0 warnings on Betaflight 2026.12.2 |
| Mount CAD | Checked with cross-sections: board fit, hook engagement, pin-tail clearance, USB window position |

## ⏳ Not yet verified (needs real hardware)

| Item | When |
|---|---|
| First power-on, rail voltages | Bring-up stage 2 |
| USB DFU and crystal start-up | Bring-up stage 3 |
| Gyro alignment (`GYRO_1_ALIGN` is a placeholder) | Bring-up stage 4: tilt the board in the Setup tab and set the alignment in Configuration |
| Motor timer / DMA allocation | CLI `timer show`, `dma show` |
| LED and beeper polarity | Bring-up stage 4–6 |
| ESC protocol | Check whether your Bullet 35A version supports DShot; otherwise use Multishot and calibrate the ESCs |
| Damper hole fit, snap-hook feel | Print the test coupon first |
| Gyro noise on 2 layers | Bring-up stage 8 |
| Flight | Not flown |

## ⚠️ Known V1 limitations

| # | Limitation | Workaround / plan for V2 |
|---|---|---|
| 1 | **No reverse-polarity protection** on the 5 V input | Keyed connector on the BEC lead; check polarity with a meter. V2: P-FET ideal diode |
| 2 | **Power tracks are 0.2 mm** (the Power net class wasn't applied). Fine at about 0.25 A | **LED strip ≤ 4 LEDs.** V2: 0.5–1 mm power tracks |
| 3 | **Barometer U401 is not assembled by JLC** (the DPS368 is "Standard PCBA only") | Hot-air solder it yourself (LGA-8), or fly without it: Betaflight flies fine, and GPS Rescue can use GPS altitude |
| 4 | **No SWD header.** Recovery is through USB DFU only | Fallback: fine wires to U101 pin 46 (PA13), 49 (PA14), 7 (NRST) for an ST-Link |
| 5 | **5 V headers unpowered on USB alone** | Test the receiver and GPS with the BEC connected (props off) |
| 6 | 2-layer board: more noise risk than 4-layer | Solid GND pours, sensor LDO, soft mount, filter tuning |
| 7 | No onboard blackbox flash | Log over serial or use a separate logger; V2: SPI flash |
| 8 | No current sensor (PC5 is a test pad only) | External current sensor, or estimate from throttle |
| 9 | No compass header | GPS Rescue uses the GPS course over ground |
| 10 | I2C SDA runs along the crystal edge on the bottom layer | Minor; watch for baro read errors |
| 11 | WS2812 data at 3.3 V into a 5 V strip | The first LED may flicker; V2: level shifter |
| 12 | No ESD protection on the UART, motor and VBAT headers | Handle with care; V2: TVS arrays |

The original, more detailed risk register is in [`design-notes/05_design_risks.md`](design-notes/05_design_risks.md). It was written before the layout, so some of its "OPEN" items have since been resolved, as shown above.
