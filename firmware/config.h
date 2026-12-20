/*
 * DWIJ-F405 V1 - DRAFT Betaflight board config (betaflight/config repository format).
 *
 * Derived from the public MATEKF405TE config (same MCU pins for gyro, baro, UART1-5, motors 1-4,
 * LED strip, beeper and battery ADC). Differences vs MATEKF405TE:
 *   - LED0/LED1 moved from PA14/PA13 (SWD pins) to PB5/PB6. V1 has no SWD header (PA13/PA14 unconnected).
 *   - No OSD (MAX7456), no SPI flash, no SD card, no UART6, no motors 5-8, no servos, no PINIO.
 *   - No current sensor fitted (PC5 is a test pad only) - ADC_CURR_PIN intentionally not defined.
 *   - Gyro alignment depends on how U301 is placed on the PCB - set after layout is frozen.
 *
 * STATUS (final audit, 12 Dec 2026): compiles with 0 errors / 0 warnings on Betaflight release 2026.12.2
 *   and on master (arm-none-eabi-gcc 13.2.1). GPS, GPS Rescue, CRSF, DPS310/DPS368 driver, ICM-42688-P,
 *   LED strip, BLHeli 4-way passthrough and MAVLink telemetry are all in the build. Not yet flown.
 * Barometer: DPS368 (preferred, in production) and DPS310 share pins, registers and chip ID 0x10;
 *   Betaflight's USE_BARO_DPS310 driver serves both.
 */

#pragma once

#define FC_TARGET_MCU     STM32F405

#define BOARD_NAME        DWIJF405
#define MANUFACTURER_ID   CUST

#define USE_GYRO
#define USE_GYRO_SPI_ICM42688P
#define USE_ACC
#define USE_ACC_SPI_ICM42688P
#define USE_BARO
#define USE_BARO_DPS310

#define BEEPER_PIN           PB9
#define MOTOR1_PIN           PC9
#define MOTOR2_PIN           PC8
#define MOTOR3_PIN           PB15
#define MOTOR4_PIN           PA8
#define LED_STRIP_PIN        PB1

/* UART1 = GPS port (J502). Build with the GPS and GPS Rescue options enabled. */
#define UART1_TX_PIN         PA9
#define UART1_RX_PIN         PA10
#define UART2_TX_PIN         PA2
#define UART2_RX_PIN         PA3
#define UART3_TX_PIN         PC10
#define UART3_RX_PIN         PC11
#define UART4_TX_PIN         PA0
#define UART4_RX_PIN         PA1
#define UART5_TX_PIN         PC12
#define UART5_RX_PIN         PD2

#define I2C1_SCL_PIN         PB8
#define I2C1_SDA_PIN         PB7

#define LED0_PIN             PB5
#define LED1_PIN             PB6

#define SPI1_SCK_PIN         PA5
#define SPI1_SDI_PIN         PB4
#define SPI1_SDO_PIN         PA7

#define ADC_VBAT_PIN         PC4

#define GYRO_1_EXTI_PIN      PC15
#define GYRO_1_CS_PIN        PC14

/* Timer/DMA options copied unchanged from MATEKF405TE for the same pins. */
#define TIMER_PIN_MAPPING \
    TIMER_PIN_MAP( 0, MOTOR1_PIN, 2,  0) \
    TIMER_PIN_MAP( 1, MOTOR2_PIN, 2,  0) \
    TIMER_PIN_MAP( 2, MOTOR3_PIN, 1,  1) \
    TIMER_PIN_MAP( 3, MOTOR4_PIN, 1,  1) \
    TIMER_PIN_MAP( 4, LED_STRIP_PIN, 2,  0) \
    TIMER_PIN_MAP( 5, BEEPER_PIN, 2, -1)

#define ADC1_DMA_OPT                    1

#define BARO_I2C_INSTANCE               I2CDEV_1
#define DEFAULT_VOLTAGE_METER_SOURCE    VOLTAGE_METER_ADC
#define DEFAULT_VOLTAGE_METER_SCALE     210      /* 20k / 1k divider, ratio 21 */
#define BEEPER_INVERTED                          /* PB9 high = AO3400A on = buzzer on */
#define SYSTEM_HSE_MHZ                  8

#define GYRO_1_SPI_INSTANCE             SPI1
#define GYRO_1_ALIGN                    CW0_DEG  /* PLACEHOLDER - set from final PCB orientation */

#define SERIALRX_UART                   SERIAL_PORT_USART2
#define DEFAULT_RX_FEATURE              FEATURE_RX_SERIAL
