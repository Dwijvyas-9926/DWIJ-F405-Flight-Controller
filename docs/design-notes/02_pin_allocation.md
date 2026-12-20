# DWIJ-F405 V1 — MCU pin allocation (STM32F405RGT6, LQFP-64)

Generated from `tools/design.py` (the same table the schematic is built from). 'MATEKF405TE' shows what the reference target used each pin for. Unused pins carry a no-connect flag in the schematic.

Timer option numbers are Betaflight `TIMER_PIN_MAP` option indices copied from MATEKF405TE. Confirm the resulting timer and DMA stream on real hardware with the CLI commands `timer show` and `dma show`.

| Pin | Name | Net on this board | Function (F405 AF) | Betaflight resource | MATEKF405TE |
|---|---|---|---|---|---|
| 1 | VBAT | +3V3 | power | - | - |
| 2 | PC13 | NC (no-connect flag) | unused | - | FLASH CS |
| 3 | PC14 | IMU_CS | GPIO out (CS) | GYRO_1_CS_PIN | GYRO CS |
| 4 | PC15 | IMU_INT | GPIO in / EXTI15 | GYRO_1_EXTI_PIN | GYRO EXTI |
| 5 | PH0 | OSC_IN | RCC_OSC_IN | SYSTEM_HSE_MHZ 8 | - |
| 6 | PH1 | OSC_OUT | RCC_OSC_OUT | - | - |
| 7 | NRST | NRST | Reset | - | - |
| 8 | PC0 | NC (no-connect flag) | unused | - | ADC EXT1 |
| 9 | PC1 | NC (no-connect flag) | unused | - | SD CS |
| 10 | PC2 | NC (no-connect flag) | unused | - | SPI2 SDI |
| 11 | PC3 | NC (no-connect flag) | unused | - | SPI2 SDO |
| 12 | VSSA | GND | power | - | - |
| 13 | VDDA | VDDA | power | - | - |
| 14 | PA0 | UART4_TX | UART4_TX AF8 | UART4_TX_PIN | UART4 TX |
| 15 | PA1 | UART4_RX | UART4_RX AF8 | UART4_RX_PIN | UART4 RX |
| 16 | PA2 | UART2_TX | USART2_TX AF7 | UART2_TX_PIN | UART2 TX |
| 17 | PA3 | UART2_RX | USART2_RX AF7 | UART2_RX_PIN | UART2 RX |
| 18 | VSS | GND | power | - | - |
| 19 | VDD | +3V3 | power | - | - |
| 20 | PA4 | NC (no-connect flag) | unused | - | PINIO1 |
| 21 | PA5 | SPI1_SCK | SPI1_SCK AF5 | SPI1_SCK_PIN | SPI1 SCK |
| 22 | PA6 | NC (no-connect flag) | unused | - | SERVO2 |
| 23 | PA7 | SPI1_MOSI | SPI1_MOSI AF5 | SPI1_SDO_PIN | SPI1 SDO |
| 24 | PC4 | VBAT_ADC | ADC12_IN14 | ADC_VBAT_PIN | ADC VBAT |
| 25 | PC5 | CURR_ADC | ADC12_IN15 | ADC_CURR_PIN (reserved) | ADC CURR |
| 26 | PB0 | NC (no-connect flag) | unused | - | ADC RSSI |
| 27 | PB1 | LED_STRIP | Timer PWM + DMA (BF option 2) | LED_STRIP_PIN | LED_STRIP |
| 28 | PB2 | BOOT1 | BOOT1 strap | - | - |
| 29 | PB10 | NC (no-connect flag) | unused | - | MOTOR6 |
| 30 | PB11 | NC (no-connect flag) | unused | - | MOTOR5 |
| 31 | VCAP_1 | VCAP1 | power | - | - |
| 32 | VDD | +3V3 | power | - | - |
| 33 | PB12 | NC (no-connect flag) | unused | - | OSD CS |
| 34 | PB13 | NC (no-connect flag) | unused | - | SPI2 SCK |
| 35 | PB14 | NC (no-connect flag) | unused | - | SERVO1 |
| 36 | PB15 | MOTOR3 | TIM1_CH3N (BF option 1) | MOTOR3_PIN | MOTOR3 |
| 37 | PC6 | NC (no-connect flag) | unused | - | UART6 TX |
| 38 | PC7 | NC (no-connect flag) | unused | - | UART6 RX |
| 39 | PC8 | MOTOR2 | TIM8_CH3 (BF option 2) | MOTOR2_PIN | MOTOR2 |
| 40 | PC9 | MOTOR1 | TIM8_CH4 (BF option 2) | MOTOR1_PIN | MOTOR1 |
| 41 | PA8 | MOTOR4 | TIM1_CH1 (BF option 1) | MOTOR4_PIN | MOTOR4 |
| 42 | PA9 | UART1_TX | USART1_TX AF7 (GPS) | UART1_TX_PIN | UART1 TX |
| 43 | PA10 | UART1_RX | USART1_RX AF7 (GPS) | UART1_RX_PIN | UART1 RX |
| 44 | PA11 | USB_DM | OTG_FS_DM AF10 | USB (fixed) | - |
| 45 | PA12 | USB_DP | OTG_FS_DP AF10 | USB (fixed) | - |
| 46 | PA13 | NC (no-connect flag) | Unused (SWD default after reset; no header in V1) | - | LED1 |
| 47 | VCAP_2 | VCAP2 | power | - | - |
| 48 | VDD | +3V3 | power | - | - |
| 49 | PA14 | NC (no-connect flag) | Unused (SWD default after reset; no header in V1) | - | LED0 |
| 50 | PA15 | NC (no-connect flag) | unused | - | MOTOR8 |
| 51 | PC10 | UART3_TX | USART3_TX AF7 | UART3_TX_PIN | UART3 TX |
| 52 | PC11 | UART3_RX | USART3_RX AF7 | UART3_RX_PIN | UART3 RX |
| 53 | PC12 | UART5_TX | UART5_TX AF8 | UART5_TX_PIN | UART5 TX |
| 54 | PD2 | UART5_RX | UART5_RX AF8 | UART5_RX_PIN | UART5 RX |
| 55 | PB3 | NC (no-connect flag) | unused | - | MOTOR7 |
| 56 | PB4 | SPI1_MISO | SPI1_MISO AF5 | SPI1_SDI_PIN | SPI1 SDI |
| 57 | PB5 | LED0 | GPIO out | LED0_PIN | PINIO2 |
| 58 | PB6 | LED1 | GPIO out | LED1_PIN | SERVO3 |
| 59 | PB7 | I2C1_SDA | I2C1_SDA AF4 | I2C1_SDA_PIN | I2C1 SDA |
| 60 | BOOT0 | BOOT0 | Boot strap | - | - |
| 61 | PB8 | I2C1_SCL | I2C1_SCL AF4 | I2C1_SCL_PIN | I2C1 SCL |
| 62 | PB9 | BEEPER | GPIO out (timer option for tones) | BEEPER_PIN | BEEPER |
| 63 | VSS | GND | power | - | - |
| 64 | VDD | +3V3 | power | - | - |

**Summary:** 45 pins connected (11 power/VCAP, 4 clock/reset/boot, 30 signals), 19 unused with no-connect flags: PA4, PA6, PA13, PA14, PA15, PB0, PB3, PB10–PB14, PC0–PC3, PC6, PC7, PC13. No SWD header in V1: firmware is flashed over USB DFU (BOOT button).
