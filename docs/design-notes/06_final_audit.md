# DWIJ-F405 V1 — Final schematic audit (12 Dec 2026)

Scope: schematic connectivity, parts, footprints, firmware config and electrical behaviour.
Not covered: the PCB layout. It doesn't exist yet and needs its own audit.

## Method
All checks ran on the netlist exported by KiCad (`kicad-cli sch export netlist`), which reflects what is drawn,
independent of `tools/design.py`.

| # | Check | Source of truth | Result |
|---|---|---|---|
| 1 | 64 MCU pins: number ↔ name ↔ every signal's alternate function | STMicroelectronics STM32_open_pin_data (STM32F405RGTx.xml) | PASS 64/64 |
| 2 | IMU pins 1–14 | TDK DS-000347 Table 10 | PASS 14/14 |
| 3 | Barometer pins 1–8 | Infineon DPS310 pin table | PASS 8/8 |
| 4 | Symbol pins ↔ footprint pads (all 85 parts) | KiCad footprint files | PASS |
| 5 | Diode / LED / MOSFET polarity, regulator pinouts | AP7361C (SOT223: 1 IN 2 GND 3 OUT), TI TPS7A20 DBV, AOS AO3400A | PASS |
| 6 | IMU land pattern geometry | TDK package drawing (2.5×3, e=0.5, D1=1.5, E1=1.0, L=0.475) | PASS |
| 7 | 45 rule checks (rails, sources, decoupling, pulls, VCAP isolation, headers, motors, divider) | Datasheets / design intent | PASS |
| 8 | Firmware compile | Betaflight 2026.12.2 + master, gcc-arm 13.2.1 | PASS, 0 errors / 0 warnings |
| 9 | Pins and timers vs MATEKF405TE | betaflight/config repo | Identical except intended changes |
| 10 | Timer options | Betaflight timer_stm32f4xx.c | TIM8 (M1,M2), TIM1 (M3,M4), TIM3 (LED), TIM11 (beeper): no conflict |
| 11 | SPICE: VBAT divider | ngspice | 25.2 V → 1.200 V; 35 V spike → 1.40 V |
| 12 | SPICE: I2C rise time (2.2k, 30 pF) | ngspice | 56 ns (limit ~120 ns at Betaflight's 800 kHz) |
| 13 | SPICE: beeper driver | ngspice | 31 mA, Vds(on) 0.35 mV, drain peak 5.8 V with D801 (212 V without) |
| 14 | Crystal start-up | ST AN2867 gm_crit | 0.55 mA/V vs 1 mA/V max (ESR 150 Ω, C0 7 pF worst case) |
| 15 | Power and thermal | Calculation | U201 0.18 W (+19 °C); USB-only path OK; BEC ≈0.3 A (0.8 A with 8 LEDs) |
| 16 | USB without VBUS sensing | Betaflight USB stack (VBUS_SENSING_ENABLED not defined) | OK |

## Changes made (BOM only — no wiring change)
- U401: order **DPS368XTSA1 (LCSC C3232508)**. The DPS310 (C130156) is NRND with low stock. The DPS368 has the same pins, package,
  registers and chip ID 0x10; Betaflight's `barometer_dps310.c` accepts ID 0x10.
- U201: LCSC **C500795** added (AP7361C-33E-13, in stock).
- Firmware: compiled hex added: `firmware/betaflight/DWIJF405/build/betaflight_2026.12.2_STM32F405_DWIJF405.hex`.

## Bugs found
None in connectivity, pin functions, polarity or firmware config.

## Still open
1. EasyEDA/KiCad ERC after import; send the exported netlist for a pin-for-pin comparison.
2. Barometer and USB-C: use the LCSC footprint of the exact part ordered; check pin 1.
3. `GYRO_1_ALIGN` once the PCB orientation is fixed (or CLI `align_board_yaw`).
4. PCB layout and its audit.
5. Optional: D802/D803 (blue/green) run at ≈0.65 mA with 1 kΩ, dim in daylight. 470 Ω would double the brightness. Not required.
