# Firmware: Betaflight target `DWIJF405`

| File | What it is |
|---|---|
| `betaflight_2026.12.2_STM32F405_DWIJF405.hex` | **Ready-to-flash** Betaflight 2026.12.2 built for this board |
| `config.h` | Board definition in the `betaflight/config` format: pins, timers, defaults |

The target is derived from MATEKF405TE (same MCU pins for the gyro, baro, UART1–5, motors 1–4, LED strip, beeper and VBAT). It differs in that:
- the LEDs are on **PB5/PB6** (not PA13/PA14)
- there is no OSD, SPI flash, SD card, UART6, motors 5–8, servos or PINIO
- there is no current sensor (PC5 is a test pad)
- `DEFAULT_VOLTAGE_METER_SCALE 210` (20k/1k divider)
- `SERIALRX_UART = UART2` by default

> ⚠️ **Never flash MATEKF405TE** (or any other stock target) on this board.

---

## 1. Install the tools
- **Betaflight Configurator** (desktop app or app.betaflight.com in Chrome/Edge)
- **Windows only:** if the board shows up as "STM32 BOOTLOADER" without a driver, use **ImpulseRC Driver Fixer** or **Zadig** (WinUSB driver)

## 2. Enter DFU mode
1. Unplug USB.
2. **Hold the BOOT button** (SW101).
3. Plug in USB-C, then release BOOT.
4. Configurator shows **DFU** in the port dropdown.

## 3. Flash
1. **Firmware Flasher** tab.
2. Turn on **Full chip erase**.
3. Click **Load Firmware [Local]** and pick `betaflight_2026.12.2_STM32F405_DWIJF405.hex`.
4. Click **Flash Firmware** and wait for "Programming: SUCCESSFUL".
5. Unplug and replug USB (without BOOT), then **Connect**.

## 4. Basic setup (Configurator)
| Tab | Setting |
|---|---|
| **Ports** | UART2 → **Serial Rx** ✔ · UART1 → **GPS** (Sensor input, 115200 or auto) |
| **Configuration** | Receiver: **Serial (via UART)**, provider **CRSF** · GPS: enable, protocol **UBLOX**, auto-config ✔ · Board alignment: see step 5 |
| **Motors** | ESC protocol: **DSHOT300** if your Bullet 35A supports DShot, otherwise **MULTISHOT** (then calibrate the ESCs) · Motor direction: as built |
| **Power & Battery** | Voltage meter scale 210 → adjust until it matches a multimeter |
| **Receiver** | Channel map AETR1234, check the sticks move the right bars |
| **Modes** | ARM on a switch; ANGLE / HORIZON; GPS RESCUE on a switch |

The same settings as a CLI script (paste into the **CLI** tab):
```text
# UART1 (index 0) = GPS, UART2 (index 1) = Serial RX
serial 0 2 115200 57600 0 115200
serial 1 64 115200 57600 0 115200
set serialrx_provider = CRSF
feature GPS
set gps_provider = UBLOX
set gps_auto_config = ON
# ESC protocol: DSHOT300 if supported, otherwise MULTISHOT
set motor_pwm_protocol = DSHOT300
save
```

## 5. Gyro alignment (must do once)
`GYRO_1_ALIGN` in `config.h` is a placeholder (`CW0_DEG`) until it's confirmed on real hardware.
1. **Setup** tab: put the board flat with the FRONT arrow (USB-C edge) pointing forward.
2. Tilt the nose down: the 3D model must pitch nose-down. Roll right: the model must roll right.
3. If not, go to **Configuration → Board and Sensor Alignment** and change the **gyro alignment** (try CW90, CW180, CW270) until all axes follow the board.
4. Save, then calibrate the accelerometer on a level surface.

## 6. Sanity checks
```text
status        # gyro ICM42688P, baro DPS310 (if U401 fitted), CPU load
timer show    # motor pins on TIM8 / TIM1, LED strip, beeper
dma show      # no DMA conflicts
```

## Rebuilding from source (optional)
1. Clone `betaflight/betaflight` (tag `2026.12.2`) and `betaflight/config`.
2. Put `config.h` at `config/configs/DWIJF405/config.h`.
3. `make configs && make DWIJF405` (needs the ARM GCC toolchain: `make arm_sdk_install`).
4. Enable GPS, GPS Rescue, CRSF and the LED strip in the build options if they aren't included by default.
