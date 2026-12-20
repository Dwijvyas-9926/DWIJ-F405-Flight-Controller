"""Generate pin-allocation and BOM tables directly from design.py (so docs can't drift from the schematic)."""
import collections, csv, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import design

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DOCS = os.path.join(ROOT, "docs")

PIN_NAMES = {1: "VBAT", 2: "PC13", 3: "PC14", 4: "PC15", 5: "PH0", 6: "PH1", 7: "NRST", 8: "PC0", 9: "PC1", 10: "PC2",
             11: "PC3", 12: "VSSA", 13: "VDDA", 14: "PA0", 15: "PA1", 16: "PA2", 17: "PA3", 18: "VSS", 19: "VDD",
             20: "PA4", 21: "PA5", 22: "PA6", 23: "PA7", 24: "PC4", 25: "PC5", 26: "PB0", 27: "PB1", 28: "PB2",
             29: "PB10", 30: "PB11", 31: "VCAP_1", 32: "VDD", 33: "PB12", 34: "PB13", 35: "PB14", 36: "PB15",
             37: "PC6", 38: "PC7", 39: "PC8", 40: "PC9", 41: "PA8", 42: "PA9", 43: "PA10", 44: "PA11", 45: "PA12",
             46: "PA13", 47: "VCAP_2", 48: "VDD", 49: "PA14", 50: "PA15", 51: "PC10", 52: "PC11", 53: "PC12",
             54: "PD2", 55: "PB3", 56: "PB4", 57: "PB5", 58: "PB6", 59: "PB7", 60: "BOOT0", 61: "PB8", 62: "PB9",
             63: "VSS", 64: "VDD"}
# Peripheral function used on this board (STM32F405 datasheet alternate-function table) and Betaflight resource.
FUNC = {
    "PC14": ("GPIO out (CS)", "GYRO_1_CS_PIN"), "PC15": ("GPIO in / EXTI15", "GYRO_1_EXTI_PIN"),
    "PH0": ("RCC_OSC_IN", "SYSTEM_HSE_MHZ 8"), "PH1": ("RCC_OSC_OUT", "-"),
    "PA0": ("UART4_TX AF8", "UART4_TX_PIN"), "PA1": ("UART4_RX AF8", "UART4_RX_PIN"),
    "PA2": ("USART2_TX AF7", "UART2_TX_PIN"), "PA3": ("USART2_RX AF7", "UART2_RX_PIN"),
    "PA5": ("SPI1_SCK AF5", "SPI1_SCK_PIN"), "PA7": ("SPI1_MOSI AF5", "SPI1_SDO_PIN"),
    "PC4": ("ADC12_IN14", "ADC_VBAT_PIN"), "PC5": ("ADC12_IN15", "ADC_CURR_PIN (reserved)"),
    "PB1": ("Timer PWM + DMA (BF option 2)", "LED_STRIP_PIN"), "PB2": ("BOOT1 strap", "-"),
    "PB15": ("TIM1_CH3N (BF option 1)", "MOTOR3_PIN"), "PC8": ("TIM8_CH3 (BF option 2)", "MOTOR2_PIN"),
    "PC9": ("TIM8_CH4 (BF option 2)", "MOTOR1_PIN"), "PA8": ("TIM1_CH1 (BF option 1)", "MOTOR4_PIN"),
    "PA9": ("USART1_TX AF7 (GPS)", "UART1_TX_PIN"), "PA10": ("USART1_RX AF7 (GPS)", "UART1_RX_PIN"),
    "PA11": ("OTG_FS_DM AF10", "USB (fixed)"), "PA12": ("OTG_FS_DP AF10", "USB (fixed)"),
    "PA13": ("Unused (SWD default after reset; no header in V1)", "-"), "PA14": ("Unused (SWD default after reset; no header in V1)", "-"),
    "PC10": ("USART3_TX AF7", "UART3_TX_PIN"), "PC11": ("USART3_RX AF7", "UART3_RX_PIN"),
    "PC12": ("UART5_TX AF8", "UART5_TX_PIN"), "PD2": ("UART5_RX AF8", "UART5_RX_PIN"),
    "PB4": ("SPI1_MISO AF5", "SPI1_SDI_PIN"), "PB5": ("GPIO out", "LED0_PIN"), "PB6": ("GPIO out", "LED1_PIN"),
    "PB7": ("I2C1_SDA AF4", "I2C1_SDA_PIN"), "PB8": ("I2C1_SCL AF4", "I2C1_SCL_PIN"),
    "PB9": ("GPIO out (timer option for tones)", "BEEPER_PIN"), "BOOT0": ("Boot strap", "-"), "NRST": ("Reset", "-"),
}
MATEK = {"PC14": "GYRO CS", "PC15": "GYRO EXTI", "PA0": "UART4 TX", "PA1": "UART4 RX", "PA2": "UART2 TX",
         "PA3": "UART2 RX", "PA5": "SPI1 SCK", "PA7": "SPI1 SDO", "PB4": "SPI1 SDI", "PC4": "ADC VBAT", "PC5": "ADC CURR",
         "PB1": "LED_STRIP", "PB15": "MOTOR3", "PC8": "MOTOR2", "PC9": "MOTOR1", "PA8": "MOTOR4", "PA9": "UART1 TX",
         "PA10": "UART1 RX", "PC10": "UART3 TX", "PC11": "UART3 RX", "PC12": "UART5 TX", "PD2": "UART5 RX",
         "PB7": "I2C1 SDA", "PB8": "I2C1 SCL", "PB9": "BEEPER", "PA13": "LED1", "PA14": "LED0", "PB5": "PINIO2",
         "PB6": "SERVO3", "PC6": "UART6 TX", "PC7": "UART6 RX", "PB12": "OSD CS", "PB13": "SPI2 SCK", "PC2": "SPI2 SDI",
         "PC3": "SPI2 SDO", "PC13": "FLASH CS", "PC1": "SD CS", "PB10": "MOTOR6", "PB11": "MOTOR5", "PB3": "MOTOR7",
         "PA15": "MOTOR8", "PB0": "ADC RSSI", "PC0": "ADC EXT1", "PA4": "PINIO1", "PA6": "SERVO2", "PB14": "SERVO1"}

mcu = design.SHEETS[0]["parts"][0]["nets"]
rows = []
for n in range(1, 65):
    nm = PIN_NAMES[n]; net = mcu[str(n)]
    func, bf = FUNC.get(nm, ("power" if net in design.POWER_NETS or net.startswith("VCAP") else "unused", "-"))
    same = "same" if MATEK.get(nm, "").replace(" ", "_").upper() in net.upper().replace("_", "_") else ""
    rows.append([n, nm, net if net != "NC" else "NC (no-connect flag)", func, bf, MATEK.get(nm, "-")])
with open(os.path.join(DOCS, "pin_allocation.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["Pin", "Name", "Net", "Peripheral function (F405 AF)", "Betaflight resource", "MATEKF405TE use"])
    w.writerows(rows)
md = ["| Pin | Name | Net on this board | Function (F405 AF) | Betaflight resource | MATEKF405TE |", "|---|---|---|---|---|---|"]
md += [f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]} | {r[5]} |" for r in rows]
open(os.path.join(DOCS, "_pin_table.md"), "w").write("\n".join(md) + "\n")

# ---------------- BOM (grouped)
groups = collections.OrderedDict()
for sh in design.SHEETS:
    for p in sh["parts"]:
        if p.get("virtual") or p.get("inbom") is False: continue
        key = (p["value"], p["fp"], p.get("mpn", ""), p.get("lcsc", ""), p.get("assembly", "Factory"))
        groups.setdefault(key, []).append(p["ref"])
with open(os.path.join(DOCS, "bom.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Qty", "References", "Value", "Footprint", "MPN", "LCSC (verified)", "Assembly"])
    for (val, fp, mpn, lcsc, asm), refs in groups.items():
        w.writerow([len(refs), " ".join(sorted(refs)), val, fp.split(":")[-1], mpn, lcsc, asm])
tp = [p["ref"] for sh in design.SHEETS for p in sh["parts"] if p.get("inbom") is False]
print("pin rows", len(rows), "bom lines", len(groups), "test pads", len(tp))
