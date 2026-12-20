# First power-on (bring-up) checklist

Work through this list **in order**. Don't move to the next stage until the current one passes. Keep **props off** throughout.

Tools: multimeter, USB-C cable, laptop with Betaflight Configurator, a 5 V bench supply or BEC (ideally current-limited to about 0.5 A).

---

## Stage 0: Visual inspection (no power)
- [ ] Under a magnifier, check the MCU (U101) pins for solder bridges, especially the fine-pitch LQFP sides.
- [ ] Check the orientation dots: U101, U201 (tab = GND), U202, U301, U701, Q801, LEDs. JLC's placement was checked before ordering.
- [ ] **U401 (barometer)** is not fitted by JLC Economic assembly, so its pads are empty unless you soldered it yourself. This is expected.
- [ ] The headers are soldered cleanly, with no bridges between pins.

## Stage 1: Short-circuit test (no power)
Multimeter on continuity or resistance mode:

| Measure between | Expect |
|---|---|
| 5V test point ↔ G | **Not** a short (more than a few hundred Ω, rising as the capacitors charge) |
| VSYS ↔ G | Not a short |
| 3V3 ↔ G | Not a short |
| 3V3S ↔ G | Not a short |

If any reads close to 0 Ω, **stop** and find the bridge before applying power.

## Stage 2: USB power
1. Plug USB-C into the laptop.
2. The **PWR LED** (red) should light.
3. Measure:

| Test point | Expect |
|---|---|
| VSYS | ≈ 4.6–4.8 V (USB 5 V minus the Schottky drop) |
| 3V3 | 3.25–3.35 V |
| 3V3S | 3.25–3.35 V |
| 5V (VIN_5V) | ≈ 0 V (normal: USB doesn't feed the 5 V header rail) |

4. Touch the regulators and the MCU. None should get warm on USB alone.

## Stage 3: USB DFU (proves the MCU, the 8 MHz crystal and USB)
1. Unplug. **Hold BOOT**, plug in USB, release BOOT.
2. On Windows the device appears as **"STM32 BOOTLOADER"** (Device Manager). On Linux, `lsusb` shows `0483:df11`.
3. If Windows shows it without a driver, run **ImpulseRC Driver Fixer** or **Zadig** (WinUSB).

✅ If DFU appears, the MCU, power, USB wiring, BOOT circuit **and the 8 MHz crystal** all work. The STM32F4 ROM bootloader needs the external crystal for USB.

❌ If nothing appears, check the crystal (Y101, C112/C113), the USB-C solder joints and the BOOT0 voltage (it should be about 3.3 V while the button is held).

## Stage 4: Flash Betaflight
Follow [`../firmware/README.md`](../firmware/README.md). After flashing:
- [ ] The board reconnects as a COM port and Configurator connects.
- [ ] The **Setup** tab shows the 3D model moving when you tilt the board (gyro OK).
- [ ] CLI `status` lists the **ICM42688P** gyro, and `BARO=DPS310` if U401 is fitted.
- [ ] The L0/L1 LEDs blink.

## Stage 5: BEC power (5 V rail)
1. Connect a current-limited 5 V supply or BEC to **J201** (check the polarity).
2. Measure **5V ≈ 5.0 V** and **VSYS ≈ 4.6–4.8 V**.
3. Check the 5 V pins on J501, J502 and the other headers read 5 V.
4. Idle current should be about **100–150 mA** with nothing connected.

## Stage 6: Peripherals
| Test | How | Pass |
|---|---|---|
| Receiver | Wire it to J501, set up the Ports and Receiver tabs | Sticks move the bars in the Receiver tab |
| GPS | Wire it to J502, enable GPS | The GPS tab shows satellites (outdoors) |
| VBAT | Connect the battery to J801 | The voltage matches a multimeter within 0.1 V (adjust `vbat_scale`) |
| Buzzer | Connect to J802 | Beeps at power-up / in Motors-tab tests |
| Timers | CLI `timer show`, `dma show` | No conflicts on the motor pins |

## Stage 7: Motors (props off!)
1. Connect the ESCs (signal + GND) and battery power to the ESCs.
2. In the **Motors** tab, accept the warning, then spin each motor slowly.
3. Check the **order** (1 = rear right, 2 = front right, 3 = rear left, 4 = front left) and the **direction** (props-in or props-out, whichever you configured).
4. Fix the direction with BLHeliSuite (passthrough) or by swapping 2 motor wires.

## Stage 8: Vibration check (props off)
1. Mount the FC in the anti-vibration tray.
2. Spin all motors at about 50 % in the Motors tab.
3. In the **Sensors** tab, gyro noise should be small and centred. Accelerometer spikes mean a loose wire or tray.

## Stage 9: First hover
Open area, low rates, angle mode first. Then download a log (no onboard flash, so use the Configurator's serial logging if needed) and tune the filters.
