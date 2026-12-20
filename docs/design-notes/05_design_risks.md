# DWIJ-F405 V1 — Unresolved design risks

Status key: **OPEN** = must be resolved before ordering · **CHECK** = verify at bring-up · **ACCEPTED** = known V1 limitation.

| # | Risk | Impact | Status | Next action |
|---|---|---|---|---|
| 1 | KiCad's built-in ERC has not been run. KiCad 7's CLI has no ERC command and KiCad 8 couldn't be installed here. A scripted ERC on KiCad's own exported netlist passed with 0 errors | A rule the script doesn't cover could be missed | OPEN | Open `fc_v1.kicad_pro` in KiCad 7/8 → Inspect → Electrical Rules Checker. Fix or accept every item |
| 2 | ICM-42688-P footprint uses KiCad `Bosch_LGA-14_3x2.5mm_P0.5mm` (same 2.5 × 3, 0.5 mm geometry). Pin-1 position and numbering not yet compared with TDK's package drawing | Wrong orientation = dead gyro | OPEN | Compare pad numbering with TDK DS-000347 §10 and the LCSC/EasyEDA footprint for C1850418 |
| 3 | DPS310 footprint uses `Bosch_LGA-8_2x2.5mm_P0.65mm_ClockwisePinNumbering`. The Infineon top-view numbering is clockwise, but the land-pattern pad sizes aren't verified | Poor solder joints or wrong pinout | OPEN | Compare with the Infineon recommended land pattern |
| 4 | DPS310XTSA1 is NRND (LCSC C130156, low/variable stock) | Can't build V1 if out of stock | RESOLVED (audit 12 Dec) | BOM now specifies DPS368XTSA1 (C3232508): same pins, package, registers and chip ID 0x10; Betaflight driver (barometer_dps310.c) accepts ID 0x10 |
| 5 | AP7361C SOT-223 comes in -E (IN-GND-OUT) and -ER (GND-OUT-IN) pinouts. LCSC lists both | Wrong variant = reversed regulator | OPEN | Order exactly **AP7361C-33E-13**; confirm the LCSC listing shows "SOT-223" not "SOT-223R" |
| 6 | Crystal: YXC X32258MOB4SI (CL 12 pF) with 15 pF C0G loads. Its ESR and the F405 HSE Gm_crit_max haven't been compared numerically | HSE may not start (no USB) | OPEN | Read ESR/C0 from the YXC datasheet; compute gm_crit and compare with DS8626 |
| 7 | USB-C footprint (HRO TYPE-C-31-M-12) chosen from the KiCad library; exact orderable LCSC part not yet matched | Pad mismatch | OPEN | Match LCSC part to footprint before PCB order |
| 8 | Two-layer board: higher sensor noise risk than the 4-layer reference | Twitchy flight, hot motors | ACCEPTED | Layout rules in `01_engineering_review.md` §4; measure gyro noise in phase 5 |
| 9 | No mounting holes: the board must be held by an external carrier | Vibration reaches the gyro | ACCEPTED | Design a soft-mounted carrier (foam/grommets); never hard-mount the PCB |
| 10 | Betaflight `DWIJF405` config not compiled or flashed yet | Build errors; wrong defaults | OPEN | Build in the Betaflight source tree (needs the ARM GCC toolchain), then flash via DFU |
| 11 | Motor timer/DMA options copied from MATEKF405TE, not verified on this hardware | Glitching outputs | CHECK | CLI `timer show` / `dma show`; scope each output |
| 12 | Status-LED and beeper polarity assumed (LED active-low, beeper active-high) | LEDs or buzzer inverted | CHECK | Toggle the inversion defines/settings if needed; no hardware change |
| 13 | EMAX Bullet 35A v1 has no DShot: no RPM filtering, and Multishot needs throttle calibration | Weaker noise filtering | ACCEPTED | Calibrate ESCs; rely on dynamic notch; consider DShot ESCs later |
| 14 | WS2812 data at 3.3 V into a 5 V strip is below the strip's VIH spec | First LED may flicker | ACCEPTED (optional circuit) | Leave J803 unpopulated unless needed; add a level shifter in V2 |
| 15 | No ESD protection on UART/motor/VBAT headers (only 47 Ω on motors) | Pin damage from static or a miswire | ACCEPTED | Handle with care; consider TVS arrays in V2 |
| 16 | No reverse-polarity protection on the 5 V input (a reversed BEC forward-biases D201) | BEC short, possible D201 damage | ACCEPTED | Keyed connector on the BEC lead; check polarity before first power-up |
| 17 | Gyro CS/INT on PC14/PC15 (low-drive backup-domain pins) | Slow edges on CS | ACCEPTED | Proven on MATEKF405TE; no action |
| 18 | ArduPilot support unverified (needs a custom hwdef; no log storage) | — | ACCEPTED | Separate task after Betaflight flight |
| 19 | Cost estimate (₹7k–11k for 2 assembled boards incl. shipping/customs) not yet confirmed by a real JLCPCB quote | Over budget | OPEN | Upload BOM + CPL for a quote once the PCB exists |
| 20 | SWD header removed (user decision, 25 Nov 2026). Recovery and flashing rely only on USB DFU (BOOT0 button, ROM bootloader) | If USB or the 8 MHz crystal fails at bring-up, there is no other way to program or diagnose the MCU | ACCEPTED | Verify USB DFU first at bring-up. Fallback: solder fine wires to U101 pins 46 (PA13), 49 (PA14), 7 (NRST) for an ST-Link |
| 21 | GPS supported on UART1 only; no external compass header. Betaflight GPS Rescue works without a compass but takes its heading from GPS course, so it needs forward speed and good satellite lock | Less precise heading during rescue | ACCEPTED | Use a GPS with ≥ 8 sats before arming; consider an I2C compass header in V2 |
| 22 | GPS draws from VIN_5V, so it is unpowered on USB-only power | Can't test GPS on USB alone | CHECK | Test GPS with the battery connected (props off) |
