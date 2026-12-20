# Hardware: KiCad project

![PCB top](../docs/images/pcb_top.png)

## Contents

| Path | What it is |
|---|---|
| `kicad/fc_v1.kicad_pro` | **Open this** in KiCad 10 |
| `kicad/fc_v1.kicad_sch` | Root sheet (overview + hierarchical sheet boxes) |
| `kicad/mcu_core.kicad_sch` | STM32F405, decoupling, crystal, BOOT, LEDs |
| `kicad/power.kicad_sch` | 5 V input, TVS, diode-OR, AP7361C and TPS7A2033 regulators |
| `kicad/imu.kicad_sch` | ICM-42688-P on SPI1 |
| `kicad/baro.kicad_sch` | DPS368 on I2C1 |
| `kicad/uart.kicad_sch` | 5 UART headers |
| `kicad/motors.kicad_sch` | 4 motor outputs with 47 Ω resistors |
| `kicad/usb_debug.kicad_sch` | USB-C, CC resistors, USBLC6 ESD |
| `kicad/aux.kicad_sch` | Battery divider, buzzer driver, LED strip, test pads |
| `kicad/fc_v1.kicad_pcb` | The routed 2-layer PCB |
| `kicad/fc_v1.kicad_sym` | Project symbol library |
| `kicad/footprints/*.pretty` | Project footprint libraries (the project opens without any global libraries) |
| `kicad/fp-lib-table`, `sym-lib-table` | Point KiCad at the local libraries above |
| `schematic/DWIJ-F405_V1_schematic.pdf` | All sheets as a PDF |
| `bom/bom_full.csv` | Full BOM: quantity, references, value, footprint, MPN, LCSC number, assembly method |
| `bom/mcu_pin_allocation.csv` | Every MCU pin and its function |
| `reports/erc_report.txt` | Electrical rules check report |

## Opening the project
1. Install **KiCad 10.0** or newer.
2. Open `kicad/fc_v1.kicad_pro`.
3. The schematic and PCB use the project-local libraries in `footprints/` and `fc_v1.kicad_sym`, so nothing extra needs installing.
4. 3D models point to KiCad's standard library variables (`KICAD7_3DMODEL_DIR` etc.). If the 3D viewer shows empty footprints, set those paths in **Preferences → Configure Paths**.

## Working on the PCB
| Task | How |
|---|---|
| Refill the GND pours | Press **B** |
| Run the design rules check | **Inspect → Design Rules Checker → Run DRC** |
| Highlight a net | Alt-click (or select a pad and press `` ` ``) |
| Plot Gerbers | See [`../manufacturing/jlcpcb/README.md`](../manufacturing/jlcpcb/README.md) for the exact settings |

## Design rules used (JLCPCB standard 2-layer)
| Rule | Value |
|---|---|
| Minimum track | 0.15 mm (signals routed at 0.2 mm) |
| Minimum clearance | 0.2 mm |
| Via | 0.6 mm pad / 0.3 mm drill |
| Copper to board edge | 0.3 mm |
| Zone | GND on F.Cu + B.Cu, 0.25 mm clearance, thermal reliefs, islands removed |

## Layout overview
- **Centre:** ICM-42688-P (U301), at the geometric centre of the board.
- **Right half:** STM32F405 (U101) with the crystal and decoupling, GPS header (J502), USB-C (J701) on the front edge.
- **Left side:** power input (J201), regulators (U201/U202), buzzer driver, UART4 (J504).
- **Edges:** every header, labelled on the silkscreen. The FRONT arrow points to the USB-C edge.
