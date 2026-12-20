# DWIJ-F405 V1 — Firmware resource allocation (Betaflight first)

## Target strategy

| Option | What | Status |
|---|---|---|
| **A. Custom config `DWIJF405` (recommended)** | `firmware/betaflight/DWIJF405/config.h`, derived from MATEKF405TE with LEDs moved and unused peripherals removed. Build from the Betaflight source tree. | Draft, **not yet compiled** |
| B. MATEKF405TE + CLI remap (bring-up fallback only) | Flash official MATEKF405TE, then `resource` commands to move the LEDs and disable missing hardware. Useful if you can't build firmware yet. | Not recommended for flight. The target expects flash/OSD hardware that is absent |

Option B commands, if you need them for bench tests: `resource LED 1 B05`, `resource LED 2 B06`, `resource FLASH_CS NONE`, `resource OSD_CS NONE`, `resource SDCARD_CS NONE`, `set blackbox_device = NONE`, `save`. Verify every command against `resource list` on your firmware version.

## Resource table

| Function | Pin | Betaflight define / setting | Notes |
|---|---|---|---|
| MCU | STM32F405RGT6 | `FC_TARGET_MCU STM32F405`, `SYSTEM_HSE_MHZ 8` | 8 MHz crystal mandatory for USB |
| Gyro/acc | SPI1 PA5/PB4/PA7, CS PC14, EXTI PC15 | `USE_GYRO_SPI_ICM42688P`, `USE_ACC_SPI_ICM42688P`, `GYRO_1_SPI_INSTANCE SPI1` | Alignment set after PCB placement (`GYRO_1_ALIGN` placeholder CW0_DEG) |
| Barometer | I2C1 PB8 SCL / PB7 SDA | `USE_BARO_DPS310`, `BARO_I2C_INSTANCE I2CDEV_1` | Address 0x76 (SDO = GND), Betaflight's DPS310 default |
| Receiver | UART2 PA2/PA3 | `SERIALRX_UART SERIAL_PORT_USART2`, `DEFAULT_RX_FEATURE FEATURE_RX_SERIAL` | Configurator: Receiver = Serial, provider CRSF |
| UART1 | PA9/PA10 | `UART1_TX_PIN`, `UART1_RX_PIN` | **GPS** (J502). Ports tab: UART1 → GPS, protocol UBLOX, auto-baud. Firmware build must include GPS + GPS Rescue |
| UART3/4/5 | PC10/PC11, PA0/PA1, PC12/PD2 | `UARTn_TX_PIN`, `UARTn_RX_PIN` | General expansion (VTX control, telemetry, etc.) |
| Motors | M1 PC9, M2 PC8, M3 PB15, M4 PA8 | `MOTORn_PIN` + `TIMER_PIN_MAP` options copied from MATEKF405TE | Bullet 35A v1: set protocol **MULTISHOT** (no DShot), calibrate ESC throttle. Bullet Pro: DShot300/600 |
| Battery voltage | PC4 | `ADC_VBAT_PIN`, `DEFAULT_VOLTAGE_METER_SCALE 210` | Check against a multimeter |
| Current | PC5 (test pad only) | not defined | Reserved for V2 |
| Beeper | PB9 | `BEEPER_PIN`, `BEEPER_INVERTED` | High = buzzer on (low-side MOSFET). If silent/inverted at bring-up, toggle the CLI beeper inversion setting |
| Status LEDs | PB5 (LED0), PB6 (LED1) | `LED0_PIN`, `LED1_PIN` | Wired active-low. If on/off appears swapped, add `LED0_INVERTED`/`LED1_INVERTED` |
| LED strip | PB1 | `LED_STRIP_PIN` + timer option 2, DMA 0 | Optional; 3.3 V logic into 5 V WS2812 is marginal |
| USB | PA11/PA12 | fixed | No VBUS sensing |
| SWD | PA13/PA14 | not used | No SWD header in V1; pins left unconnected. Flash via USB DFU only |

## Timer/DMA check plan (on hardware)

1. CLI `timer show`: M1/M2 on TIM8, M3/M4 on TIM1, LED strip on its option-2 timer.
2. CLI `dma show`: no stream used twice by an enabled function.
3. With MULTISHOT, the motor outputs don't use timer DMA. Bit-banged DShot (Betaflight's F4 default) uses GPIO-port DMA instead. Both should be re-checked if you later move to a DShot ESC.

## ArduPilot (future, unverified)

An STM32F405 with 1 MB flash can run ArduPilot (the Matek F405 family has official targets), but this board would need **its own `hwdef.dat`**: LEDs moved, no SD card or dataflash for logging, 5 UARTs. ArduPilot without log storage works but loses logging. No claim of support until a hwdef is built and tested.
