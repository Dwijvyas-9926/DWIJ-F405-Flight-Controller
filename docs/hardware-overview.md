# Hardware overview

This page walks through the board one circuit block at a time: what it does, which parts it uses, and why. The schematic sheet for each block is linked so you can follow along.

![Block diagram](images/block_diagram.png)

---

## 1. Power

![Power schematic](images/schematic/03_power.png)

| Item | Part | Purpose |
|---|---|---|
| J201 | 2-pin header | 5 V input from an external BEC |
| D201 | SMF5.0A TVS | Clamps voltage spikes from the BEC/ESC wiring |
| C201 / C202 | 10 µF + 100 nF | Input bulk and high-frequency decoupling |
| D202 / D203 | B5819W Schottky | Diode-OR: BEC and USB both feed **VSYS** without back-feeding each other |
| U201 | **AP7361C-33E** (SOT-223, 1 A) | Main **+3V3**: MCU, LEDs, I2C pull-ups |
| U202 | **TPS7A2033** (low-noise LDO) | **+3V3_SENS**: gyro and barometer only, so digital noise stays off the sensor supply |
| D204 | Red LED | PWR indicator |

**How it behaves:**

| Supply | Result |
|---|---|
| BEC only | Everything runs. The 5 V header pins are live. |
| USB only | MCU and sensors run, so Configurator works. **The 5 V header pins are off** (receiver, GPS, buzzer, LEDs). |
| Both | Whichever is higher supplies VSYS. Neither can damage the other. |

Current budget: about **0.25 A** from the BEC without an LED strip. A BEC of **≥ 2 A** gives plenty of margin. Full numbers: [`design-notes/03_power_tree.md`](design-notes/03_power_tree.md).

![Power tree](images/power_tree.png)

---

## 2. MCU core

![MCU schematic](images/schematic/02_mcu_core.png)

- **STM32F405RGT6** (LQFP-64): the same MCU as most commercial F4 flight controllers, so Betaflight's support for it is mature.
- **Decoupling:** a 100 nF capacitor beside every VDD pin, 4.7 µF bulk, 2.2 µF on VCAP1 and VCAP2. VDDA is filtered through a ferrite bead (FB101) with 1 µF + 100 nF.
- **Clock:** **8 MHz crystal** (Y101) with 15 pF C0G load capacitors, kept close to the MCU on the top layer. The USB clock needs it.
- **Boot:** BOOT0 is pulled down (normal run). The **BOOT button** pulls it high so the ROM DFU bootloader starts. BOOT1/PB2 is pulled down.
- **Reset:** NRST has a 100 nF capacitor (no reset button; replugging USB resets the board).

---

## 3. IMU (gyro + accelerometer)

![IMU schematic](images/schematic/04_imu.png)

- **TDK ICM-42688-P**, the current Betaflight favourite for low noise.
- **SPI1** at up to 24 MHz: PA5 SCK, PB4 MISO, PA7 MOSI. **CS on PC14**, **INT on PC15** (data-ready interrupt that keeps the loop in time).
- Powered from **+3V3_SENS**, with 100 nF + 2.2 µF on VDD and 10 nF on VDDIO, as in the TDK datasheet.
- **Placed at the exact centre of the board**, with only its own nets routed underneath. The centre is the point that moves least when the frame flexes, and it matches the damper pattern of the mount.

---

## 4. Barometer

![Baro schematic](images/schematic/05_barometer.png)

- **Infineon DPS368** on **I2C1** (PB8 SCL, PB7 SDA), address **0x76**, with 2.2 kΩ pull-ups.
- It is register-compatible with the DPS310, so Betaflight's `USE_BARO_DPS310` driver handles it.
- Used for altitude hold and GPS Rescue.

---

## 5. UARTs

![UART schematic](images/schematic/06_uarts.png)

Every UART header has the same pin order: **1 = 5V, 2 = GND, 3 = FC TX, 4 = FC RX**. All are 3.3 V logic.

| UART | Header | Use |
|---|---|---|
| UART1 | J502 | **GPS** |
| UART2 | J501 | **ELRS / CRSF receiver** (CRSF isn't inverted, so no inverter is needed) |
| UART3/4/5 | J503/J504/J505 | Spare: VTX SmartAudio/Tramp, telemetry, MSP DisplayPort |

---

## 6. Motor outputs

![Motors schematic](images/schematic/07_motors.png)

- 4 timer outputs (**PC9, PC8, PB15, PA8**), each with a **47 Ω** series resistor that limits ringing and protects the pins.
- **Signal and GND only.** ESC power comes straight from the battery or PDB and never passes through the FC.
- Supported protocols: DShot (150/300/600), Multishot, Oneshot, PWM.

---

## 7. USB-C

![USB schematic](images/schematic/08_usb.png)

- USB 2.0 Full-Speed device on PA11/PA12. **5.1 kΩ CC resistors** make it work with any USB-C cable or charger.
- **USBLC6-2SC6** ESD protection on D+, D− and VBUS.
- The D+/D− pair is about 20 mm long, routed without vias, and the connector sits flush with the board edge.

---

## 8. Aux and battery

![Aux schematic](images/schematic/09_aux_battery.png)

| Function | Circuit |
|---|---|
| **Battery voltage** | J801 → 20 kΩ / 1 kΩ divider → PC4. Ratio 21, so 6S at 25.2 V reads 1.2 V at the ADC |
| **Current sense** | PC5 brought to a test pad only. No sensor on V1 |
| **Buzzer** | PB9 → AO3400A N-MOSFET (low-side switch) → J802, with a 1N4148W flyback diode |
| **LED strip** | PB1 (timer + DMA) → 47 Ω → J803 data. WS2812 strips |
| **Status LEDs** | PB5 (L0, blue), PB6 (L1, green) |

---

## 9. PCB

![PCB top](images/pcb_top.png)

| Parameter | Value |
|---|---|
| Size | 70 × 40 mm, no mounting holes |
| Stack-up | 2 layers, 1.6 mm FR-4, 1 oz copper |
| Ground | Solid GND pour on **both** layers, stitched with vias |
| Rules | 0.15 mm track / 0.2 mm clearance minimum, vias 0.6/0.3 mm (JLC standard) |
| Placement | IMU at the centre; MCU on the right; power on the left; headers around the edges; USB-C on the FRONT edge |
| Check result | KiCad DRC: **0 errors, 0 unconnected**; 4 cosmetic warnings (silk near the edge, library mismatch) |

The bottom layer is almost all GND, with a few signal jumpers:

![PCB bottom](images/pcb_bottom.png)
