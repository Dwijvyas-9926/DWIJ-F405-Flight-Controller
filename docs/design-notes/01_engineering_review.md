# DWIJ-F405 V1 — Engineering review: original guide vs final V1

Status: schematic **draft V1**, 25 Nov 2026. The schematic matches the design table pin for pin (scripted check on KiCad's exported netlist, 0 errors). KiCad's own ERC, footprint verification against the manufacturer drawings, and the PCB layout are **not done yet** (see `05_design_risks.md`).

## 1. What changed from `DIY_F405_Flight_Controller_Guide.html`

| Area | Original guide | Final V1 (this schematic) | Reason |
|---|---|---|---|
| PCB | 36 × 36 mm, 4-layer, 30.5 mm holes | **70 × 40 mm, 2-layer, 1.6 mm, no holes** | Your V1 decision. Needs an external carrier/mount and a careful 2-layer ground strategy (section 4) |
| Firmware | Flash official MATEKF405TE unchanged | **Custom Betaflight config `DWIJF405`** (draft in `firmware/`) | LEDs moved, peripherals removed; MATEKF405TE no longer describes the hardware exactly |
| UARTs | 6 (UART1–6) | **5 (UART1–5)**, UART6 pins PC6/PC7 unused | Your requirement |
| GPS / compass | GPS on UART1, compass on I2C1 | **GPS-ready on UART1 (J502, 5 V/GND/TX/RX)**; no compass header, I2C1 carries only the baro | Your requirement (GPS compatibility added 25 Nov; no extra parts) |
| Status LEDs | PA14 / PA13 (shared with SWD) | **PB5 / PB6** (dedicated GPIO) | Dedicated pins. SWD header removed from V1 (user decision, 25 Nov); PA13/PA14 left unconnected |
| Motors | 4 + pads for M5–M8 | **4 only**; PB10, PB11, PB3, PA15 unused | Your requirement |
| Gyro decoupling | 100 nF on VDD and VDDIO | **VDD: 100 nF + 2.2 µF; VDDIO: 10 nF** | Matches the TDK datasheet BOM (C1/C2/C3) |
| Connectors | Solder pads | **2.54 mm through-hole headers** for power, VBAT sense, UARTs, motors, buzzer, LED strip | Hand-solderable (hybrid assembly), room on 70 × 40 mm |
| Passives | Mostly 0402 | **0603** (10 µF and 4.7 µF in 0805) | Reworkable by hand; board area allows it |
| Test points | Not specified | **TP201–205** (VIN_5V, VSYS, +3V3, +3V3_SENS, GND), **TP301** (IMU_INT), **TP801/802** (CURR_ADC, VBAT_ADC) | Bring-up and debugging |
| Current sensing | Test pad on PC5 | Unchanged: **test pad only**, no amplifier | Your requirement |
| OSD, flash, SD | Already dropped | Still absent | — |

**Kept unchanged:** STM32F405RGT6; ICM-42688-P on SPI1 (PA5/PB4/PA7, CS PC14, INT PC15); DPS310 on I2C1 (PB7/PB8) at 0x76; UART1–5 pin pairs; motors PC9/PC8/PB15/PA8 with 47 Ω; BAT divider 20k/1k on PC4; beeper on PB9 via AO3400A; LED strip on PB1 (optional); 8 MHz crystal; BOOT0 pull-down + button; PB2 pull-down; USB-C with CC resistors and USBLC6-2SC6; diode-OR power with AP7361C-33E and TPS7A2033.

## 2. Revised architecture

```
5V BEC ──J201──┬─ D201 TVS, C201, C202 ── VIN_5V ──┬── D202 ─┐
               │                                    ├── 5 V on RX, UART1/3/4/5, buzzer, LED-strip headers
USB-C VBUS ────┴─ U701 ESD ────────────────────────────── D203 ─┤
                                                                ├── VSYS ─┬─ U201 AP7361C-33E ── +3V3 ─┬─ MCU VDD×4, VBAT, LEDs, I2C pull-ups
                                                                          │                            └─ FB101 ── VDDA
                                                                          └─ U202 TPS7A2033 ── +3V3_SENS ── ICM-42688-P, DPS310
STM32F405RGT6 ── SPI1 ── ICM-42688-P (dedicated bus)
              ── I2C1 ── DPS310 (0x76)
              ── UART1..5 ── headers (UART2 = ELRS/CRSF, UART1 = GPS)
              ── TIM8/TIM1 ── 47 Ω ── M1..M4 headers (signal + GND)
              ── PC4 ADC ── 20k/1k divider ── VBAT sense header
              ── PB9 → AO3400A → buzzer; PB5/PB6 → LEDs; PB1 → LED strip
              ── PA11/PA12 ── USB-C;  BOOT0 button (USB DFU);  no SWD header
```

Schematic sheets (hierarchical, `fc_v1.kicad_sch` is the top level): 1 MCU Core · 2 Power Management · 3 IMU · 4 Barometer · 5 UART and CRSF · 6 Motor Outputs · 7 USB-C · 8 Aux I/O and Battery Sensing. Inter-sheet signals use global labels; power nets use power symbols.

## 3. Pin allocation — verification status

Full 64-pin table: `02_pin_allocation.md` / `pin_allocation.csv`.

| Check | Result | Source |
|---|---|---|
| LQFP-64 power/VCAP/BOOT0 pin numbers | Verified: VCAP_1 = 31, VCAP_2 = 47, VDD 19/32/48/64, VSS 18/63, VDDA 13, VSSA 12, VBAT 1, BOOT0 60 | ST CubeMX pin report, DS8626, and KiCad's ST-generated symbol all agree |
| UART pins (5) | Same pins as the Betaflight MATEKF405TE config, which runs on this MCU | Betaflight target config |
| SPI1, I2C1, ADC, beeper, LED strip | Same pins as MATEKF405TE | Betaflight target config |
| Motor timers and DMA | Same pins and `TIMER_PIN_MAP` options as MATEKF405TE (M1 TIM8_CH4, M2 TIM8_CH3, M3 TIM1_CH3N, M4 TIM1_CH1) | Betaflight target config; confirm on the board with CLI `timer` and `dma` |
| LED0/LED1 on PB5/PB6 | Plain GPIO, no conflict (MATEKF405TE used them for PINIO2/SERVO3) | — |
| ICM-42688-P pins | Verified against TDK DS-000347 Table 10 | TDK datasheet |
| DPS310 pins | Verified against the Infineon pin configuration; SDO→GND = 0x76 | Infineon product brief / datasheet |
| TPS7A2033 (SOT-23-5) | 1 IN, 2 GND, 3 EN, 4 NC, 5 OUT | TI datasheet |
| AP7361C-33E (SOT-223) | 1 IN, 2 GND (tab), 3 OUT for the **-E** suffix; -ER differs | Diodes datasheet |
| USBLC6-2SC6 | 1/6 I/O1, 3/4 I/O2, 2 GND, 5 VBUS | ST via KiCad library symbol |

## 4. Two-layer board: what it means for this design

- **Bottom layer = continuous GND pour.** Route almost everything on top. Keep bottom cuts short and never under SPI1, the crystal or USB D+/D−.
- **The gyro is the priority:** board centre, away from U201 and the 5 V input; +3V3_SENS routed as a short dedicated trace from U202; gyro capacitors on the top layer next to their pins with their own GND vias.
- **USB pair:** about 90 Ω differential is hard to hit exactly on 1.6 mm two-layer board. At full-speed (12 Mbit/s) and with a short route (< 25 mm) this is acceptable; keep the pair together over solid GND.
- **Expect somewhat more gyro noise than a four-layer board.** Mitigate with layout, soft-mounting the carrier, and Betaflight filtering. Measure it in phase 5 (props-off motor run + blackbox via USB MSP or gyro graph).

## 5. Assembly recommendation

| Who | Parts | Why |
|---|---|---|
| Factory (JLCPCB economic PCBA, top side) | **STM32F405 LQFP-64**, ICM-42688-P, DPS310, USB-C, crystal, regulators, diodes, MOSFET, USBLC6, all 0603/0805 passives | LQFP-64 at 0.5 mm pitch is not reliable by hand without flux, magnification and drag-soldering practice; a bridged MCU pin is hard to find. LGA parts need reflow |
| You | 2.54 mm headers, BOOT tact switch, three 0603 LEDs | Fine with a basic iron |

Hybrid like this keeps the critical, hard-to-inspect joints in the factory and leaves you the mechanical parts.

## 6. Unresolved issues

Moved to `05_design_risks.md` (19 items, with owner and next action).
