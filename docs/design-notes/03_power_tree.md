# DWIJ-F405 V1 — Power tree

## Nets

| Net | Source | Loads | Notes |
|---|---|---|---|
| VIN_5V | External regulated 5 V BEC via J201 | D202 anode; 5 V pins of J501–J505, J802 (buzzer), J803 (LED strip) | D201 SMF5.0A TVS + C201 10 µF + C202 100 nF at the input. **Never raw LiPo.** |
| VBUS | USB-C J701 (A4/A9/B4/B9) | U701 pin 5, D203 anode | Not connected to any MCU pin (no VBUS sensing) |
| VSYS | D202 (from VIN_5V) and D203 (from VBUS), B5819W | U201 IN, U202 IN and EN | ≈ 4.6 V on the BEC, ≈ 4.4–4.7 V on USB. C203 10 µF |
| +3V3 | U201 AP7361C-33E (1 A, SOT-223) | MCU VDD×4 + VBAT, FB101 → VDDA, LEDs, I2C pull-ups, CS-free logic | C204 10 µF in; C205 10 µF + C206 100 nF out (≥ 2.2 µF required) |
| +3V3_SENS | U202 TPS7A2033 (300 mA, 7 µVrms) | ICM-42688-P VDD/VDDIO, DPS310 VDD/VDDIO/CSB, gyro CS pull-up | C207 1 µF in; C208 2.2 µF out (≥ 1 µF required). EN tied to IN |
| VDDA | +3V3 through FB101 (600 Ω @ 100 MHz) | MCU VDDA pin 13 (ADC, PLL, reset) | C109 1 µF + C110 100 nF |

## Isolation (USB ⇄ BEC)

| Case | Behaviour |
|---|---|
| BEC only | VIN_5V → D202 → VSYS. D203 reverse-biased: nothing reaches VBUS/USB. |
| USB only | VBUS → D203 → VSYS: MCU and sensors run, Betaflight Configurator connects. D202 reverse-biased: **5 V header pins stay unpowered** (receiver, buzzer, LED strip off). |
| Both | Higher source supplies VSYS; neither can push current into the other. |

## Current budget (V1, no storage, no OSD)

| Load | Rail | Typical |
|---|---|---|
| STM32F405 at 168 MHz | +3V3 | ~90 mA (check DS8626 run-mode table for max) |
| LEDs (power + 2 status, 1 kΩ) | +3V3 | ~4 mA |
| I2C pull-ups (2 × 2.2 kΩ, worst case low) | +3V3 | ~3 mA |
| **+3V3 total** | | **~100 mA (design 150 mA)** |
| ICM-42688-P + DPS310 | +3V3_SENS | ~2 mA |
| ELRS receiver | VIN_5V | ~100 mA |
| Buzzer | VIN_5V | ~30 mA |
| WS2812 strip, 60 mA per LED at full white (optional) | VIN_5V | 0–480 mA |
| GPS module on J502 (UART1) | VIN_5V | ~30–60 mA typical (M8N/M10 class; check your module) |
| Devices on UART3/4/5 5 V pins | VIN_5V | as fitted |
| **BEC total** | | **~0.25 A without LED strip; up to ~0.75 A with 8 LEDs → use a ≥ 2 A BEC** |

## Thermal and dropout

- U201: P = (4.65 − 3.3) V × 0.15 A ≈ **0.20 W**; θJA ≈ 110 °C/W (SOT-223, minimum pad) → ≈ 22 °C rise. Add copper on the tab (GND) to lower it.
- U202: (4.65 − 3.3) × 0.002 A ≈ 3 mW. Negligible.
- Worst-case USB: 4.75 V − ~0.35 V (B5819W) = 4.4 V ≥ 3.3 V + dropout (AP7361C ≈ 360 mV at 1 A, far less at 0.15 A). ✔
- D202/D203: 0.15–0.3 A × ~0.35 V ≈ 0.1 W each, worst case. ✔

## Battery sensing (not a power rail)

VBAT_IN (J801 pin 1, thin wire from PDB battery +) → R801 20 kΩ 1% → VBAT_ADC (PC4) → R802 1 kΩ 1% → GND, with C801 100 nF.
25.2 V → 1.20 V at the ADC (limit 3.3 V; max measurable ≈ 69 V). R801 dissipation 30 mW (0603 rating 100 mW, 75 V working). Divider current 1.2 mA from the battery while connected. Betaflight scale 210.

## Two-layer layout rules for power

1. Put J201, D201, C201 at one board edge; route VIN_5V as a ≥ 0.6 mm trace, away from the gyro.
2. U201 near the input edge with a GND copper area on its tab; U202 close to the gyro, so +3V3_SENS is short (U202 input can come from VSYS over a longer trace).
3. Bottom layer: continuous GND pour. Stitch top GND fills to it every few mm.
4. The 5 V header ground pins and the VBAT sense ground all return to the same GND pour. Do not create separate ground islands.
