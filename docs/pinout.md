# Pinout

![Pin map](images/pin_map.png)

All external connectors are 2.54 mm through-hole headers. **Pin 1 is the square pad.** The silkscreen next to every header names its pins.

## External connectors

| Header | Pin 1 | Pin 2 | Pin 3 | Pin 4 | MCU pins | Notes |
|---|---|---|---|---|---|---|
| **J201** POWER | 5Vin | GND | | | | Regulated 5 V BEC only (≥ 2 A). **No LiPo.** |
| **J801** BATT | VBAT | GND | | | PC4 (ADC) | 20k/1k divider, `vbat_scale = 210`; up to ~69 V full scale |
| **J501** UART2 | 5V | GND | TX2 | RX2 | PA2 / PA3 | **ELRS receiver** (CRSF) |
| **J502** UART1 | 5V | GND | TX1 | RX1 | PA9 / PA10 | **GPS** |
| **J503** UART3 | 5V | GND | TX3 | RX3 | PC10 / PC11 | Spare |
| **J504** UART4 | 5V | GND | TX4 | RX4 | PA0 / PA1 | Spare |
| **J505** UART5 | 5V | GND | TX5 | RX5 | PC12 / PD2 | Spare |
| **J601** M1 | Signal | GND | | | PC9 (TIM8_CH4) | Rear-right in Betaflight QUAD-X |
| **J602** M2 | Signal | GND | | | PC8 (TIM8_CH3) | Front-right |
| **J603** M3 | Signal | GND | | | PB15 (TIM1_CH3N) | Rear-left |
| **J604** M4 | Signal | GND | | | PA8 (TIM1_CH1) | Front-left |
| **J802** BUZ | BZ+ (5 V) | BZ− (switched) | | | PB9 → AO3400A | Active 5 V buzzer |
| **J803** LED | 5V | GND | LED data | | PB1 (TIM + DMA) | WS2812, **≤ 4 LEDs** on this board |
| **J701** USB-C | | | | | PA11 / PA12 | USB 2.0 FS, ESD-protected |

> **UART wiring rule:** cross TX and RX. The device's **TX** goes to the FC's **RX**, and the device's **RX** goes to the FC's **TX**.

> **5 V header pins** are fed from the BEC (VIN_5V). They are **off when the board runs on USB only**.

## Test points and LEDs

| Label | Net | Expected |
|---|---|---|
| 5V (TP201) | VIN_5V | 5.0 V (BEC) |
| VSYS (TP202) | after the OR diodes | ≈ 4.6–4.8 V |
| 3V3 (TP203) | +3V3 | 3.30 V |
| 3V3S (TP204) | +3V3_SENS | 3.30 V |
| G (TP205) | GND | 0 V |
| INT (TP301) | gyro interrupt | pulse train once Betaflight runs |
| VBADC (TP802) | battery divider output | VBAT / 21 |
| CURR (TP801) | PC5 | Spare ADC input (no current sensor fitted) |
| **PWR** LED | +3V3 | On whenever 3V3 is up |
| **L0 / L1** LEDs | PB5 / PB6 | Betaflight status LEDs |
| **BOOT** (SW101) | BOOT0 | Hold while plugging in USB → DFU mode |

## Full MCU pin allocation (STM32F405RGT6, LQFP-64)

Machine-readable: [`../hardware/bom/mcu_pin_allocation.csv`](../hardware/bom/mcu_pin_allocation.csv). Full table, including the unused pins: [`design-notes/02_pin_allocation.md`](design-notes/02_pin_allocation.md).

| Function | MCU pin | Betaflight resource |
|---|---|---|
| Gyro SPI1 SCK / MISO / MOSI | PA5 / PB4 / PA7 | SPI1 |
| Gyro CS / INT | PC14 / PC15 | GYRO_1_CS / GYRO_1_EXTI |
| Baro I2C1 SCL / SDA | PB8 / PB7 | I2C1 |
| UART1 (GPS) TX / RX | PA9 / PA10 | UART1 |
| UART2 (RX) TX / RX | PA2 / PA3 | UART2 = SERIALRX |
| UART3 TX / RX | PC10 / PC11 | UART3 |
| UART4 TX / RX | PA0 / PA1 | UART4 |
| UART5 TX / RX | PC12 / PD2 | UART5 |
| Motors 1–4 | PC9, PC8, PB15, PA8 | MOTOR1–4 |
| LED strip | PB1 | LED_STRIP |
| Beeper | PB9 | BEEPER (inverted) |
| Status LEDs | PB5, PB6 | LED0, LED1 |
| Battery ADC | PC4 | ADC_VBAT |
| USB D− / D+ | PA11 / PA12 | USB |
| Crystal | PH0 / PH1 | 8 MHz HSE |
| Not connected | PA4, PA6, PA13, PA14, PA15, PB0, PB3, PB10–PB14, PC0–PC3, PC6, PC7, PC13 | — |
