# Changelog

## V1.0 — December 2026 (design complete, pre-build)

**Hardware**
- STM32F405RGT6 + ICM-42688-P + DPS368, 70 × 40 mm, 2-layer, KiCad 10
- 5 UARTs (GPS on UART1, ELRS on UART2), 4 motor outputs, VBAT sense, buzzer, LED strip, USB-C DFU
- Diode-OR BEC/USB power, AP7361C main LDO, TPS7A2033 sensor LDO
- GND pour on both layers with stitching vias; IMU at the board centre
- Full silkscreen pin labelling and FRONT arrow
- DRC: 0 errors, 0 unconnected

**Manufacturing**
- JLCPCB Gerbers/drill, BOM and CPL with checked rotations (Economic PCBA)

**Firmware**
- Betaflight 2026.12.2 target `DWIJF405` (derived from MATEKF405TE, LEDs moved to PB5/PB6, peripherals removed)

**Mechanical**
- 3D-printed snap-in tray + damper base plate (Pixhawk-style rubber balls), parametric CadQuery source

**Design history**
- Nov 2026: architecture and schematic (originally from the DIY F405 guide; resized to 70 × 40 mm 2-layer, UART6 and motors 5–8 dropped, SWD removed, GPS port added)
- Dec 2026: placement and hand routing, GND pours, silkscreen, design audit, JLC files, anti-vibration mount

## Planned for V2
- Reverse-polarity protection on the 5 V input
- Wider power tracks (Power net class)
- SWD pads, SPI flash for blackbox, current sensor
- Level shifter for the LED strip, TVS arrays on the headers
- Mounting holes / 30.5 mm pattern option
