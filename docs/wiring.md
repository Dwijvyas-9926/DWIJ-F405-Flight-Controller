# Wiring the FC into a quad

![Wiring diagram](images/wiring_diagram.png)

## What you need

| Item | Notes |
|---|---|
| 4 × ESC | EMAX Bullet 35A (or any ESC that takes PWM, Multishot or DShot) |
| 5 V BEC | ≥ 2 A, regulated. Fed from the battery or PDB |
| ELRS receiver | Any CRSF receiver |
| GPS | u-blox M8/M10 class, UART |
| Buzzer (optional) | 5 V active buzzer |
| WS2812 strip (optional) | ≤ 4 LEDs on this board |
| Wire | 26–28 AWG silicone for signals; 2.54 mm female housings (Dupont/JST-XH style) or direct solder |

## Step by step

### 1. Power: BEC → J201
- BEC **+5 V → 5Vin** (pin 1, square pad), BEC **GND → G**.
- **Check the polarity twice.** V1 has no reverse-polarity protection. A reversed BEC is shorted through the TVS diode.
- Never connect the battery directly to J201.

### 2. Battery sense: battery → J801
- Battery **+ → VBAT**, battery **− → G**. These thin wires only measure voltage; they carry no load.

### 3. ESCs → J601–J604 (motor signals)
| ESC on motor | Header | Position (QUAD-X, top view) |
|---|---|---|
| Motor 1 | J601 | Rear right |
| Motor 2 | J602 | Front right |
| Motor 3 | J603 | Rear left |
| Motor 4 | J604 | Front left |

- Connect only the ESC **signal** wire to **M** and the ESC **signal ground** to **G**.
- **Do not** connect the ESC's BEC +5 V wire (if it has one) to the FC.
- ESC power leads go to the battery or PDB.

### 4. Receiver → J501 (UART2)
| Receiver | J501 |
|---|---|
| 5V | 5V (pin 1) |
| GND | G (pin 2) |
| **TX** | **RX2** (pin 4) |
| **RX** | **TX2** (pin 3) |

### 5. GPS → J502 (UART1)
| GPS | J502 |
|---|---|
| 5V / VCC | 5V |
| GND | G |
| **TX** | **RX1** |
| **RX** | **TX1** |

Mount the GPS on a mast, away from the VTX and power wires, with the antenna facing the sky.

### 6. Optional
- **Buzzer → J802:** buzzer + → BZ+, buzzer − → BZ−.
- **LED strip → J803:** 5V, G, DIN → LED.
- **Spare UARTs (J503/4/5):** VTX control (SmartAudio/Tramp), telemetry, etc.

### 7. Final checks before the battery
- [ ] No bare wire or solder bridge between neighbouring header pins
- [ ] BEC polarity checked with a multimeter
- [ ] Every wire to the FC has a **small slack loop**, so it can't carry vibration past the dampers
- [ ] **Props off** for all bench testing
- [ ] First battery connection through a **smoke stopper** or current-limited bench supply
