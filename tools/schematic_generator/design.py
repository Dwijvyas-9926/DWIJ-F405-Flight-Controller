"""
Single source of truth for the DWIJ-F405 V1 flight controller schematic.

Every component, value, footprint and pin->net connection is defined here.
gen_kicad.py turns this into KiCad 7 schematic files; check_netlist.py
re-reads the KiCad-exported netlist and compares it back to this table.

Net naming:
  power nets (drawn with power symbols): GND, +3V3, +3V3_SENS, VSYS, VIN_5V, VBUS, VDDA
  'NC'  -> explicit no-connect flag
  any other string -> net label (global label if used on more than one sheet)
"""

POWER_NETS = {
    "GND": ("power", "GND"),
    "+3V3": ("power", "+3V3"),
    "VBUS": ("power", "VBUS"),
    "+3V3_SENS": ("fc_v1", "+3V3_SENS"),
    "VSYS": ("fc_v1", "VSYS"),
    "VIN_5V": ("fc_v1", "VIN_5V"),
    "VDDA": ("fc_v1", "VDDA"),
}

# Footprint shorthands
R0603 = "Resistor_SMD:R_0603_1608Metric"
C0603 = "Capacitor_SMD:C_0603_1608Metric"
C0805 = "Capacitor_SMD:C_0805_2012Metric"
HDR = lambda n: f"Connector_PinHeader_2.54mm:PinHeader_1x{n:02d}_P2.54mm_Vertical"
TP = "TestPoint:TestPoint_Pad_D1.5mm"

def R(ref, val, pos, n1, n2, fp=R0603, **kw):
    return dict(ref=ref, lib="Device", sym="R", value=val, fp=fp, pos=pos, nets={"1": n1, "2": n2}, **kw)

def C(ref, val, pos, n1, n2, fp=C0603, **kw):
    return dict(ref=ref, lib="Device", sym="C", value=val, fp=fp, pos=pos, nets={"1": n1, "2": n2}, **kw)

def CONN(ref, val, pos, nets, **kw):
    n = len(nets)
    return dict(ref=ref, lib="Connector_Generic", sym=f"Conn_01x{n:02d}", value=val, fp=HDR(n), pos=pos,
                nets={str(i + 1): v for i, v in enumerate(nets)}, assembly="Hand", **kw)

def TPT(ref, net, pos):
    return dict(ref=ref, lib="Connector", sym="TestPoint", value=f"TP_{net}", fp=TP, pos=pos, nets={"1": net},
                assembly="PCB pad (no part)", inbom=False)

def FLAG(ref, net, pos):
    return dict(ref=ref, lib="power", sym="PWR_FLAG", value="PWR_FLAG", fp="", pos=pos, nets={"1": net}, virtual=True)


SHEETS = []

# ---------------------------------------------------------------- 1. MCU CORE
mcu_nets = {
    "1": "+3V3",          # VBAT -> treated as VDD (no backup battery)
    "2": "NC",            # PC13 (low-drive backup-domain pin, unused)
    "3": "IMU_CS",        # PC14 GYRO_1_CS
    "4": "IMU_INT",       # PC15 GYRO_1_EXTI
    "5": "OSC_IN",        # PH0
    "6": "OSC_OUT",       # PH1
    "7": "NRST",
    "8": "NC", "9": "NC", "10": "NC", "11": "NC",   # PC0..PC3 unused
    "12": "GND",          # VSSA
    "13": "VDDA",
    "14": "UART4_TX", "15": "UART4_RX",           # PA0 / PA1
    "16": "UART2_TX", "17": "UART2_RX",           # PA2 / PA3  (CRSF receiver)
    "18": "GND", "19": "+3V3",                    # VSS / VDD (pin 63 VSS is stacked on 18 in the symbol)
    "20": "NC",           # PA4
    "21": "SPI1_SCK",     # PA5
    "22": "NC",           # PA6
    "23": "SPI1_MOSI",    # PA7
    "24": "VBAT_ADC",     # PC4  ADC123_IN14
    "25": "CURR_ADC",     # PC5  reserved, test pad only
    "26": "NC",           # PB0
    "27": "LED_STRIP",    # PB1
    "28": "BOOT1",        # PB2 / BOOT1
    "29": "NC", "30": "NC",                       # PB10 / PB11 (motor 5/6 in Matek map, unused in V1)
    "31": "VCAP1", "32": "+3V3",
    "33": "NC", "34": "NC", "35": "NC",           # PB12..PB14
    "36": "MOTOR3",       # PB15
    "37": "NC", "38": "NC",                       # PC6 / PC7 (UART6 not used in V1)
    "39": "MOTOR2",       # PC8
    "40": "MOTOR1",       # PC9
    "41": "MOTOR4",       # PA8
    "42": "UART1_TX", "43": "UART1_RX",           # PA9 / PA10
    "44": "USB_DM", "45": "USB_DP",               # PA11 / PA12
    "46": "NC",           # PA13 (SWD removed in V1; reset default SWDIO)
    "47": "VCAP2", "48": "+3V3",
    "49": "NC",           # PA14 (SWD removed in V1; reset default SWCLK)
    "50": "NC",           # PA15
    "51": "UART3_TX", "52": "UART3_RX",           # PC10 / PC11
    "53": "UART5_TX", "54": "UART5_RX",           # PC12 / PD2
    "55": "NC",           # PB3
    "56": "SPI1_MISO",    # PB4
    "57": "LED0",         # PB5  (dedicated status LED)
    "58": "LED1",         # PB6
    "59": "I2C1_SDA",     # PB7
    "60": "BOOT0",
    "61": "I2C1_SCL",     # PB8
    "62": "BEEPER",       # PB9
    "63": "GND", "64": "+3V3",
}
SHEETS.append(dict(
    name="MCU Core", file="mcu_core.kicad_sch", paper="A3",
    notes=[
        (20, 17, "MCU CORE - STM32F405RGT6 (LQFP-64)\nPin map follows Betaflight MATEKF405TE where possible; LEDs on PB5/PB6. No SWD header in V1 (PA13/PA14 no-connect); flash via USB DFU (BOOT button).\nVCAP_1 (31) and VCAP_2 (47): 2.2 uF to GND ONLY. Never connect to 3.3 V.\nVBAT (1) tied to +3V3 (no backup cell). VDDA via FB101. One 100 nF per VDD pin, placed at the pin."),
        (15, 185, "VERIFY: crystal CL. Y101 = YXC X32258MOB4SI (8 MHz, CL 12 pF). C112/C113 = 2 x (CL - Cstray 5 pF) = 14 pF -> 15 pF C0G.\nRe-check against the crystal datasheet and the STM32F405 HSE Gm_crit_max (DS8626) before ordering."),
    ],
    parts=[
        dict(ref="U101", lib="MCU_ST_STM32F4", sym="STM32F405RGTx", value="STM32F405RGT6",
             fp="Package_QFP:LQFP-64_10x10mm_P0.5mm", pos=(200, 150), nets=mcu_nets,
             mpn="STM32F405RGT6", lcsc="C15742", assembly="Factory"),
        C("C101", "100nF", (100, 60), "+3V3", "GND", note="VDD pin 19"),
        C("C102", "100nF", (115, 60), "+3V3", "GND", note="VDD pin 32"),
        C("C103", "100nF", (130, 60), "+3V3", "GND", note="VDD pin 48"),
        C("C104", "100nF", (145, 60), "+3V3", "GND", note="VDD pin 64"),
        C("C105", "100nF", (160, 60), "+3V3", "GND", note="VBAT pin 1"),
        C("C106", "4.7uF", (85, 60), "+3V3", "GND", fp=C0805, note="MCU bulk"),
        C("C107", "2.2uF", (100, 230), "VCAP1", "GND", note="VCAP_1 pin 31, X5R/X7R, ESR<2R"),
        C("C108", "2.2uF", (115, 230), "VCAP2", "GND", note="VCAP_2 pin 47, X5R/X7R, ESR<2R"),
        dict(ref="FB101", lib="Device", sym="FerriteBead", value="600R@100MHz", fp="Inductor_SMD:L_0603_1608Metric",
             pos=(270, 60), nets={"1": "+3V3", "2": "VDDA"}, mpn="Sunlord GZ1608D601TF (or BLM18PG601SN1D)", assembly="Factory"),
        C("C109", "1uF", (285, 60), "VDDA", "GND", note="VDDA bulk"),
        C("C110", "100nF", (300, 60), "VDDA", "GND", note="VDDA HF"),
        C("C111", "100nF", (85, 120), "GND", "NRST", note="NRST filter"),
        R("R101", "10k", (85, 160), "GND", "BOOT0", note="BOOT0 pull-down"),
        dict(ref="SW101", lib="Switch", sym="SW_Push", value="BOOT", fp="Button_Switch_SMD:SW_SPST_TL3342",
             pos=(85, 185), nets={"1": "+3V3", "2": "BOOT0"}, mpn="TL3342 (or eq. 4.2x3.2 SMD tact)", assembly="Hand"),
        R("R102", "10k", (300, 150), "BOOT1", "GND", note="PB2/BOOT1 pull-down"),
        dict(ref="Y101", lib="Device", sym="Crystal_GND24", value="8MHz CL12pF", fp="Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm",
             pos=(100, 120), nets={"1": "OSC_IN", "2": "GND", "3": "OSC_OUT", "4": "GND"},
             mpn="YXC X32258MOB4SI", lcsc="C2682775", assembly="Factory"),
        C("C112", "15pF C0G", (120, 140), "OSC_IN", "GND"),
        C("C113", "15pF C0G", (135, 140), "OSC_OUT", "GND"),
        FLAG("#FLG101", "VDDA", (300, 85)),
    ]))

# ---------------------------------------------------------------- 2. POWER
SHEETS.append(dict(
    name="Power Management", file="power.kicad_sch", paper="A3",
    notes=[
        (20, 17, "POWER - external regulated 5 V BEC (VIN_5V) and USB VBUS, OR-ed by Schottky diodes into VSYS.\nUSB cannot back-feed the BEC and the BEC cannot back-feed the PC (D202/D203).\nU201 AP7361C-33E (SOT-223, pins 1=IN 2=GND/tab 3=OUT for the -E suffix ONLY; the -ER suffix differs).\nU202 TPS7A2033 (SOT-23-5: 1=IN 2=GND 3=EN 4=NC 5=OUT). EN tied to IN - internal pull-down keeps it OFF if EN floats.\nNEVER connect raw LiPo to VIN_5V. Peripheral 5 V pads (RX, UARTs, buzzer, LED strip) are on VIN_5V and are OFF on USB-only power."),
    ],
    parts=[
        CONN("J201", "5V_IN", (40, 90), ["VIN_5V", "GND"], note="From external 5 V BEC, >=2 A"),
        dict(ref="D201", lib="Device", sym="D_Zener", value="SMF5.0A", fp="Diode_SMD:D_SOD-123F",
             pos=(70, 110), nets={"1": "VIN_5V", "2": "GND"}, mpn="SMF5.0A (unidirectional TVS)", assembly="Factory",
             rot=90),
        C("C201", "10uF 16V", (85, 110), "VIN_5V", "GND", fp=C0805),
        C("C202", "100nF", (100, 110), "VIN_5V", "GND"),
        dict(ref="D202", lib="Device", sym="D_Schottky", value="B5819W", fp="Diode_SMD:D_SOD-123",
             pos=(130, 80), nets={"1": "VSYS", "2": "VIN_5V"}, mpn="B5819W", assembly="Factory"),
        dict(ref="D203", lib="Device", sym="D_Schottky", value="B5819W", fp="Diode_SMD:D_SOD-123",
             pos=(130, 130), nets={"1": "VSYS", "2": "VBUS"}, mpn="B5819W", assembly="Factory"),
        C("C203", "10uF 16V", (165, 110), "VSYS", "GND", fp=C0805),
        dict(ref="U201", lib="Regulator_Linear", sym="AP7361C-33E", value="AP7361C-33E-13", fp="Package_TO_SOT_SMD:SOT-223-3_TabPin2",
             pos=(220, 80), nets={"1": "VSYS", "2": "GND", "3": "+3V3"}, mpn="AP7361C-33E-13", lcsc="C500795", assembly="Factory"),
        C("C204", "10uF 16V", (195, 105), "VSYS", "GND", fp=C0805, note="U201 input, >=1uF"),
        C("C205", "10uF 10V", (245, 105), "+3V3", "GND", fp=C0805, note="U201 output, >=2.2uF for stability"),
        C("C206", "100nF", (260, 105), "+3V3", "GND"),
        dict(ref="U202", lib="fc_v1", sym="TPS7A2033PDBV", value="TPS7A2033PDBVR", fp="Package_TO_SOT_SMD:SOT-23-5",
             pos=(220, 160), nets={"1": "VSYS", "2": "GND", "3": "VSYS", "4": "NC", "5": "+3V3_SENS"},
             mpn="TPS7A2033PDBVR", lcsc="C2862740", assembly="Factory"),
        C("C207", "1uF", (195, 185), "VSYS", "GND", note="U202 input"),
        C("C208", "2.2uF", (245, 185), "+3V3_SENS", "GND", note="U202 output, >=1uF"),
        R("R201", "1k", (300, 90), "+3V3", "PWR_LED_A"),
        dict(ref="D204", lib="Device", sym="LED", value="RED", fp="LED_SMD:LED_0603_1608Metric",
             pos=(300, 120), nets={"1": "GND", "2": "PWR_LED_A"}, rot=90, assembly="Hand", note="Power LED (hardware, no MCU)"),
        TPT("TP201", "VIN_5V", (40, 200)),
        TPT("TP202", "VSYS", (60, 200)),
        TPT("TP203", "+3V3", (80, 200)),
        TPT("TP204", "+3V3_SENS", (100, 200)),
        TPT("TP205", "GND", (120, 200)),
        FLAG("#FLG201", "VIN_5V", (55, 75)),
        FLAG("#FLG202", "GND", (55, 115)),
        FLAG("#FLG203", "VSYS", (165, 80)),
    ]))

# ---------------------------------------------------------------- 3. IMU
SHEETS.append(dict(
    name="IMU ICM-42688-P", file="imu.kicad_sch", paper="A4",
    notes=[
        (15, 17, "IMU - TDK ICM-42688-P, 4-wire SPI on SPI1 (dedicated bus).\nPins verified against TDK DS-000347 Table 10: RESV 2,3,10,11 = NC or GND; RESV 7 = GND; pin 9 INT2/FSYNC = GND if unused.\nDecoupling per TDK BOM: C301 0.1uF + C302 2.2uF on VDD (pin 8); C303 10nF on VDDIO (pin 5). Place within 1 mm of pins.\nFootprint: KiCad Bosch_LGA-14_3x2.5mm_P0.5mm (BMI160-compatible geometry). VERIFY pin-1 location/numbering against TDK package drawing before release."),
    ],
    parts=[
        dict(ref="U301", lib="fc_v1", sym="ICM-42688-P", value="ICM-42688-P", fp="Package_LGA:Bosch_LGA-14_3x2.5mm_P0.5mm",
             pos=(140, 110),
             nets={"1": "SPI1_MISO", "2": "GND", "3": "GND", "4": "IMU_INT", "5": "+3V3_SENS", "6": "GND", "7": "GND",
                   "8": "+3V3_SENS", "9": "GND", "10": "GND", "11": "GND", "12": "IMU_CS", "13": "SPI1_SCK", "14": "SPI1_MOSI"},
             mpn="ICM-42688-P", lcsc="C1850418", assembly="Factory"),
        C("C301", "100nF", (60, 90), "+3V3_SENS", "GND", note="VDD pin 8"),
        C("C302", "2.2uF", (75, 90), "+3V3_SENS", "GND", note="VDD pin 8"),
        C("C303", "10nF", (90, 90), "+3V3_SENS", "GND", note="VDDIO pin 5"),
        R("R301", "10k", (60, 140), "+3V3_SENS", "IMU_CS", note="CS pull-up: gyro deselected during MCU boot"),
        TPT("TP301", "IMU_INT", (230, 140)),
    ]))

# ---------------------------------------------------------------- 4. BARO
SHEETS.append(dict(
    name="Barometer DPS310", file="baro.kicad_sch", paper="A4",
    notes=[
        (15, 17, "BAROMETER - Infineon DPS368 (DPS310-compatible) on I2C1 (PB7 SDA / PB8 SCL).\nPins per Infineon pin configuration: 1 GND, 2 CSB, 3 SDI(SDA), 4 SCK(SCL), 5 SDO, 6 VDDIO, 7 GND, 8 VDD.\nCSB high = I2C mode. SDO low = address 0x76 (Betaflight DPS310 driver default).\nI2C pull-ups 2.2k to +3V3 (one pair for the bus; no external compass in V1).\nPART: order DPS368XTSA1 (LCSC C3232508). DPS310 is NRND; DPS368 has the same pins, registers and chip ID (0x10), so Betaflight's DPS310 driver works.\nFootprint: BMP280-compatible LGA-8 2.0x2.5 P0.65 - confirm against the LCSC/EasyEDA footprint of the part you order."),
    ],
    parts=[
        dict(ref="U401", lib="fc_v1", sym="DPS310", value="DPS368XTSA1",
             fp="Package_LGA:Bosch_LGA-8_2x2.5mm_P0.65mm_ClockwisePinNumbering", pos=(140, 110),
             nets={"1": "GND", "2": "+3V3_SENS", "3": "I2C1_SDA", "4": "I2C1_SCL", "5": "GND", "6": "+3V3_SENS",
                   "7": "GND", "8": "+3V3_SENS"},
             mpn="DPS368XTSA1 (alt: DPS310XTSA1 C130156, NRND)", lcsc="C3232508", assembly="Factory"),
        C("C401", "100nF", (60, 90), "+3V3_SENS", "GND", note="VDD pin 8"),
        C("C402", "100nF", (75, 90), "+3V3_SENS", "GND", note="VDDIO pin 6"),
        R("R401", "2.2k", (220, 90), "+3V3", "I2C1_SDA"),
        R("R402", "2.2k", (240, 90), "+3V3", "I2C1_SCL"),
    ]))

# ---------------------------------------------------------------- 5. UART / CRSF
SHEETS.append(dict(
    name="UART and CRSF Receiver", file="uart.kicad_sch", paper="A4",
    notes=[
        (15, 17, "UARTs - five ports. Pin order on every header: 1 = 5V, 2 = GND, 3 = FC TX, 4 = FC RX.\nJ501 = ELRS/CRSF receiver on UART2: receiver TX -> J501 pin 4 (FC RX, PA3); receiver RX -> J501 pin 3 (FC TX, PA2).\nCRSF is not inverted: no inverter. 3.3 V logic. 5 V is VIN_5V (absent on USB-only power).\nJ502 = GPS port on UART1 (same as MATEKF405TE): GPS TX -> J502 pin 4 (FC RX, PA10); GPS RX -> J502 pin 3 (FC TX, PA9). UART only, no compass/I2C header."),
    ],
    parts=[
        CONN("J501", "UART2_CRSF", (40, 80), ["VIN_5V", "GND", "UART2_TX", "UART2_RX"]),
        CONN("J502", "UART1_GPS", (110, 80), ["VIN_5V", "GND", "UART1_TX", "UART1_RX"]),
        CONN("J503", "UART3", (180, 80), ["VIN_5V", "GND", "UART3_TX", "UART3_RX"]),
        CONN("J504", "UART4", (40, 150), ["VIN_5V", "GND", "UART4_TX", "UART4_RX"]),
        CONN("J505", "UART5", (110, 150), ["VIN_5V", "GND", "UART5_TX", "UART5_RX"]),
    ]))

# ---------------------------------------------------------------- 6. MOTORS
SHEETS.append(dict(
    name="Motor Outputs", file="motors.kicad_sch", paper="A4",
    notes=[
        (15, 17, "MOTOR OUTPUTS - signal + GND only. ESC power comes from the PDB, never through this board.\nM1 PC9 (TIM8_CH4) | M2 PC8 (TIM8_CH3) | M3 PB15 (TIM1_CH3N) | M4 PA8 (TIM1_CH1) - as Betaflight MATEKF405TE TIMER_PIN_MAP options.\n47R series resistors damp ringing and limit fault current. Betaflight quad-X order: M1 rear-right, M2 front-right, M3 rear-left, M4 front-left."),
    ],
    parts=[
        R("R601", "47R", (60, 80), "MOTOR1", "M1_OUT"),
        R("R602", "47R", (60, 130), "MOTOR2", "M2_OUT"),
        R("R603", "47R", (150, 80), "MOTOR3", "M3_OUT"),
        R("R604", "47R", (150, 130), "MOTOR4", "M4_OUT"),
        CONN("J601", "M1", (100, 80), ["M1_OUT", "GND"]),
        CONN("J602", "M2", (100, 130), ["M2_OUT", "GND"]),
        CONN("J603", "M3", (190, 80), ["M3_OUT", "GND"]),
        CONN("J604", "M4", (190, 130), ["M4_OUT", "GND"]),
    ]))

# ---------------------------------------------------------------- 7. USB + DEBUG
SHEETS.append(dict(
    name="USB-C", file="usb_debug.kicad_sch", paper="A4",
    notes=[
        (15, 17, "USB-C (device, USB 2.0 FS). D- -> PA11, D+ -> PA12. A6/B6 and A7/B7 joined at the connector.\nCC1/CC2: separate 5.1k pull-downs (UFP). VBUS goes only to U701 and to D203 (power sheet) - no VBUS sensing (PA9 is UART1 TX).\nU701 USBLC6-2SC6: I/O1 pins 1+6 = D-, I/O2 pins 3+4 = D+ (flow-through), pin 5 VBUS, pin 2 GND."),
    ],
    parts=[
        dict(ref="J701", lib="Connector", sym="USB_C_Receptacle_USB2.0_16P", value="USB-C 16P",
             fp="Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12", pos=(60, 110),
             nets={"A1": "GND", "A12": "GND", "B1": "GND", "B12": "GND", "A4": "VBUS", "A9": "VBUS", "B4": "VBUS", "B9": "VBUS",
                   "A5": "CC1", "B5": "CC2", "A6": "USB_DP", "B6": "USB_DP", "A7": "USB_DM", "B7": "USB_DM",
                   "A8": "NC", "B8": "NC", "S1": "GND"},
             mpn="HRO TYPE-C-31-M-12", assembly="Factory"),
        R("R701", "5.1k", (110, 150), "CC1", "GND"),
        R("R702", "5.1k", (125, 150), "CC2", "GND"),
        dict(ref="U701", lib="Power_Protection", sym="USBLC6-2SC6", value="USBLC6-2SC6", fp="Package_TO_SOT_SMD:SOT-23-6",
             pos=(160, 110), nets={"1": "USB_DM", "6": "USB_DM", "3": "USB_DP", "4": "USB_DP", "5": "VBUS", "2": "GND"},
             mpn="USBLC6-2SC6", assembly="Factory"),
        FLAG("#FLG701", "VBUS", (110, 80)),
    ]))

# ---------------------------------------------------------------- 8. AUX + VBAT
SHEETS.append(dict(
    name="Aux IO and Battery Sensing", file="aux.kicad_sch", paper="A3",
    notes=[
        (20, 17, "BATTERY SENSE - VBAT_IN (thin wire from PDB battery +) -> R801 20k / R802 1k -> PC4. Ratio 21 = Betaflight vbat_scale 210.\n25.2 V (6S full) -> 1.20 V at ADC. R801 dissipation 30 mW (0603 rated 100 mW). Fault current if R802 opens: <1 mA via pin clamp.\nPC5 CURR_ADC reserved: test pad only, no current sensor in V1.\nBEEPER - PB9 drives AO3400A low-side switch (BEEPER_INVERTED in Betaflight = high to sound). D801 flyback: fit for magnetic buzzers.\nSTATUS LEDs on PB5 (LED0) / PB6 (LED1), active-low: +3V3 -> 1k -> LED -> pin. LED STRIP on PB1 (optional; 3.3 V drive into 5 V WS2812 is marginal)."),
    ],
    parts=[
        CONN("J801", "VBAT_SENSE", (40, 100), ["VBAT_IN", "GND"], note="Battery + sense wire, 3S-6S"),
        R("R801", "20k 1%", (90, 90), "VBAT_IN", "VBAT_ADC"),
        R("R802", "1k 1%", (90, 130), "VBAT_ADC", "GND"),
        C("C801", "100nF", (110, 130), "VBAT_ADC", "GND"),
        TPT("TP801", "CURR_ADC", (140, 110)),
        TPT("TP802", "VBAT_ADC", (155, 110)),
        CONN("J802", "BUZZER", (200, 80), ["VIN_5V", "BUZ_N"], note="5 V active buzzer"),
        dict(ref="D801", lib="Diode", sym="1N4148W", value="1N4148W", fp="Diode_SMD:D_SOD-123",
             pos=(240, 80), nets={"1": "VIN_5V", "2": "BUZ_N"}, rot=90, mpn="1N4148W", assembly="Factory",
             note="Flyback - fit for magnetic buzzer"),
        dict(ref="Q801", lib="Transistor_FET", sym="AO3400A", value="AO3400A", fp="Package_TO_SOT_SMD:SOT-23",
             pos=(240, 130), nets={"1": "BEEPER_G", "2": "GND", "3": "BUZ_N"}, mpn="AO3400A", assembly="Factory"),
        R("R803", "47R", (200, 130), "BEEPER", "BEEPER_G"),
        R("R804", "10k", (215, 160), "BEEPER_G", "GND"),
        R("R805", "1k", (60, 190), "+3V3", "LED0_A"),
        dict(ref="D802", lib="Device", sym="LED", value="BLUE", fp="LED_SMD:LED_0603_1608Metric",
             pos=(60, 225), nets={"1": "LED0", "2": "LED0_A"}, rot=90, assembly="Hand", note="LED0 status"),
        R("R806", "1k", (90, 190), "+3V3", "LED1_A"),
        dict(ref="D803", lib="Device", sym="LED", value="GREEN", fp="LED_SMD:LED_0603_1608Metric",
             pos=(90, 225), nets={"1": "LED1", "2": "LED1_A"}, rot=90, assembly="Hand", note="LED1 status"),
        R("R807", "47R", (150, 200), "LED_STRIP", "LED_STRIP_OUT"),
        CONN("J803", "LED_STRIP", (200, 200), ["VIN_5V", "GND", "LED_STRIP_OUT"], note="Optional WS2812"),
    ]))


# ---------------------------------------------------------------- LCSC part numbers
# Verified on jlcpcb.com / lcsc.com (Dec 2026). Applied to every part that has no
# explicit lcsc= above. Exported as LCSC / "Supplier Part" / Supplier properties so
# EasyEDA Pro's Device Standardization can match them.
LCSC_BY_VALUE = {
    # capacitors
    "100nF": "C14663", "4.7uF": "C1779", "2.2uF": "C23630", "1uF": "C15849",
    "15pF C0G": "C1644", "10nF": "C57112", "10uF 16V": "C15850", "10uF 10V": "C15850",
    # resistors (all UNI-ROYAL 0603 1%, JLC Basic)
    "10k": "C25804", "1k": "C21190", "1k 1%": "C21190", "2.2k": "C4190", "5.1k": "C23186",
    "20k 1%": "C4184", "47R": "C23182",
    # misc
    "600R@100MHz": "C1002", "SMF5.0A": "C669056", "B5819W": "C8598", "1N4148W": "C81598",
    "AO3400A": "C20917", "USBLC6-2SC6": "C7519", "RED": "C2286", "BLUE": "C2288",
    "GREEN": "C12624", "USB-C 16P": "C165948", "BOOT": "C2886894",
}
LCSC_BY_FP = {
    HDR(2): "C53055672",   # 1x2 2.54 mm pin header
    HDR(3): "C2937625",    # 1x3 2.54 mm pin header
    HDR(4): "C2691448",    # 1x4 2.54 mm pin header
}
for _sh in SHEETS:
    for _p in _sh["parts"]:
        if _p.get("virtual") or _p.get("inbom") is False or _p.get("lcsc"):
            continue
        _c = LCSC_BY_VALUE.get(_p["value"]) or LCSC_BY_FP.get(_p.get("fp"))
        if _c:
            _p["lcsc"] = _c
