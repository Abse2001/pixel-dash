# CM4 connector pin map of the AM3354 module: every CM4 pin (1-200) -> module net, AM3354 ball and pin-mux mode.
# Output: cm4/cm4-map.json (read by plan.ts) and fab/cm4-pinmap.csv.
#
# Pin names: Raspberry Pi CM4 datasheet, Table 6 "Pinout for the Raspberry Pi Compute Module 4" (pp. 16-21), parsed into
# cm4-pins.json and checked line by line against the datasheet text.
# Functions: the AM3354 peripheral that matches the Pi's own function on that pin where one exists (I2C1 on GPIO2/3,
# SPI0 on GPIO7-11, UART0 on GPIO14/15, eHRPWM1 on GPIO12/13, McASP0 on the PCM pins GPIO18-21, CLKOUT2 on GPCLK0,
# I2C0 on ID_SD/ID_SC, I2C2 on SCL0/SDA0, MMC0 on the CM4Lite SD pins, USB0 on the USB pair). Every ball/mode pair is
# checked against the AM335x pin-attribute table (SPRS717L Table 4-2, parsed into am3354-mux.json).
# GPIO0-27 use manually selected 1.8/3.3 V; fixed carrier interfaces use translators.
# HDMI0 is driven by the on-module IT66121FN; HDMI1, MIPI CSI/DSI, PCIe, Ethernet (no PHY), the video DAC and the wireless controls have no counterpart: NC.
import json, os, csv, sys
D = os.path.dirname(os.path.abspath(__file__))
mux = json.load(open(D + "/am3354-mux.json"))
cm4 = {r["pin"]: r["cm4"] for r in json.load(open(D + "/cm4-pins.json"))}

used = {}
def ball(sig, b):
    """ball b in the mode that carries sig (signal name as in the TI table, case-insensitive)"""
    modes = mux[b]["modes"]
    hit = [int(k) for k, s in modes.items() if s.lower() == sig.lower()]
    assert hit, (sig, b, modes)
    assert b not in used, (b, used[b], sig)
    used[b] = sig
    return b, hit[0]

M = {}
def S(pin, net, b=None, mode=None, func="", note=""):
    assert pin not in M, pin
    M[pin] = dict(cm4=cm4[pin], net=net, ball=b, mode=mode, func=func, note=note)

# ---- supplies (Table 6, pins 77-90; section 5) ----
for p, c in cm4.items():
    if c == "GND": S(p, "GND")
    elif c.startswith("+5V"): S(p, "VIN_5V", note="main power input from the carrier, 4.75-5.25 V; the six pins are joined on the module")
    elif c.startswith("CM4_3.3V"): S(p, "CM4_3V3", note="CM4: 3.3 V output to the carrier, 600 mA. Here: its own TLV62569 buck (2 A) from +5 V, enabled by the module's VDD_3V3, so it is off while GLOBAL_EN is low")
    elif c.startswith("CM4_1.8V"): S(p, "CM4_1V8", note="CM4: 1.8 V output to the carrier, 600 mA. Here: its own TLV62569 buck (2 A) from +5 V, enabled from CM4_3V3 through an RC delay (about 3 ms)")

def F(pin, net, sig, b, func, note=""):
    bb, md = ball(sig, b); S(pin, net, bb, md, func, note)

# USB0_VBUS (P15) is the AM335x's fail-safe VBUS comparator input, 0-5.25 V (SPRS717L 5.1 note, 5.4): it watches the 5 V input
used["P15"] = "USB0_VBUS"
# ---- Pi functions on their AM335x counterparts ----
F(36, "ID_SD", "i2c0_sda", "C17", "I2C0 SDA (Pi ID_SD: HAT EEPROM bus)", "shared with the TPS65217 PMIC (I2C address 0x24), 4.7 kOhm pull-up to VDD_3V3 on the module")
F(35, "ID_SC", "i2c0_scl", "C16", "I2C0 SCL (Pi ID_SC)", "shared with the TPS65217 PMIC, 4.7 kOhm pull-up to VDD_3V3 on the module")
F(58, "GPIO2", "I2C1_SDA", "E18", "I2C1 SDA (Pi SDA1)", "1.8 kOhm pull-up to VDD_3V3 on the module, as on the CM4")
F(56, "GPIO3", "I2C1_SCL", "E17", "I2C1 SCL (Pi SCL1)", "1.8 kOhm pull-up to VDD_3V3 on the module, as on the CM4")
F(82, "SDA0", "I2C2_SDA", "D18", "I2C2 SDA (Pi SDA0, camera/display bus)", "1.8 kOhm pull-up to VDD_3V3 on the module (CM4: to CM4_3.3V)")
F(80, "SCL0", "I2C2_SCL", "D17", "I2C2 SCL (Pi SCL0)", "1.8 kOhm pull-up to VDD_3V3 on the module (CM4: to CM4_3.3V)")
F(55, "GPIO14", "uart0_txd", "E16", "UART0 TXD (Pi TXD0; AM335x ROM boot console)")
F(51, "GPIO15", "uart0_rxd", "E15", "UART0 RXD (Pi RXD0)")
F(37, "GPIO7", "spi0_cs1", "C15", "SPI0 CS1 (Pi SPI0_CE1)")
F(39, "GPIO8", "spi0_cs0", "A16", "SPI0 CS0 (Pi SPI0_CE0)")
F(40, "GPIO9", "spi0_d0", "B17", "SPI0 D0 (Pi SPI0_MISO; AM335x D0/D1 direction is set in software)")
F(44, "GPIO10", "spi0_d1", "B16", "SPI0 D1 (Pi SPI0_MOSI)")
F(38, "GPIO11", "spi0_sclk", "A17", "SPI0 SCLK (Pi SPI0_SCLK)")
F(31, "GPIO12", "ehrpwm1A", "U14", "eHRPWM1A (Pi PWM0)")
F(28, "GPIO13", "ehrpwm1B", "T14", "eHRPWM1B (Pi PWM1)")
F(49, "GPIO18", "mcasp0_aclkx", "A13", "McASP0 ACLKX (Pi PCM_CLK); mode 1 = eHRPWM0A")
F(26, "GPIO19", "mcasp0_fsx", "B13", "McASP0 FSX (Pi PCM_FS); mode 1 = eHRPWM0B")
F(27, "GPIO20", "mcasp0_axr1", "D13", "McASP0 AXR1 (Pi PCM_DIN)")
F(25, "GPIO21", "mcasp0_axr0", "D12", "McASP0 AXR0 (Pi PCM_DOUT)")
F(54, "GPIO4", "clkout2", "D14", "CLKOUT2 (Pi GPCLK0)")
# plain GPIOs (mode 7)
# (balls on the processor's two outer rings where possible: the inner balls of the north-east corner are taken by
# the peripherals above, and the plain GPIOs escape east and run round the corner to J1)
for p, net, sig, b in [(34, "GPIO5", "gpio3_9", "K18"), (30, "GPIO6", "gpio0_28", "K17"), (29, "GPIO16", "gpio3_10", "L18"),
                       (50, "GPIO17", "gpio3_18", "B12"), (46, "GPIO22", "gpio0_0", "M17"), (47, "GPIO23", "gpio3_21", "A14"),
                       (45, "GPIO24", "gpio0_19", "A15"), (41, "GPIO25", "gpio0_7", "C18"), (24, "GPIO26", "gpio2_18", "L17"),
                       (48, "GPIO27", "gpio0_1", "M18")]:
    F(p, net, sig, b, "GPIO " + sig)
# SD card on the carrier (CM4Lite pins): MMC0, 4-bit, 3.3 V
F(57, "SD_CLK", "mmc0_clk", "G17", "MMC0 CLK")
F(62, "SD_CMD", "mmc0_cmd", "G18", "MMC0 CMD")
F(63, "SD_DAT0", "mmc0_dat0", "G16", "MMC0 DAT0")
F(67, "SD_DAT1", "mmc0_dat1", "G15", "MMC0 DAT1")
F(69, "SD_DAT2", "mmc0_dat2", "F18", "MMC0 DAT2")
F(61, "SD_DAT3", "mmc0_dat3", "F17", "MMC0 DAT3")
for p in (64, 68, 70, 72): S(p, None, note="NC: MMC0 is 4-bit")
F(75, "SD_PWR_ON", "gpio0_16", "J18", "GPIO gpio0_16 (drive high to power the carrier's SD card)",
  "10 kOhm pull-up to VDD_3V3 on the module (CM4 datasheet pin 75: needed to boot from the SD card), overriding the ball's internal pull-down so the carrier's SD switch is on through the ROM boot")
# USB0 is peripheral-only. Carrier USB mux control must never drive AM335x analog ID.
F(105, "USB0_DP", "USB0_DP", "N17", "USB0 D+ (90 ohm pair)")
F(103, "USB0_DM", "USB0_DM", "N18", "USB0 D-")
S(101, "USB_ID_CARRIER", func="carrier-only USB mux control; isolated from CPU",
  note="CM4IO R8/R11 generate about 2.5 V with J11 attached. AM335x P16 analog USB0_ID must remain open for device boot and must never be driven by this voltage. Existing control copper has a 0.40 mm edge isolation gap; no bridge fitted. USB host hub unsupported.")
# LEDs and camera enable: GPIOs, active-low LED drive as on the CM4
F(21, "PI_NLED_ACTIVITY", "gpio3_1", "H17", "GPIO gpio3_1", "active-low activity LED drive (software)")
F(95, "PI_LED_NPWR", "gpio3_4", "J17", "GPIO gpio3_4", "active-low power LED drive, buffered on the carrier (as on the CM4)")
F(97, "CAMERA_GPIO", "gpio0_29", "H18", "GPIO gpio0_29")
# ---- control pins ----
F(92, "RUN_PG", "porz", "B15", "AM335x PWRONRSTn (cold reset input)",
  "CM4 RUN_PG: low resets the CPU, high = power good. Driven by the PMIC PGOOD through an open-drain buffer (SN74LVC1G07), 10 kOhm pull-up to VDD_3V3: the carrier may also pull it low")
S(100, "NEXTRST_OUT", func="delayed open-drain carrier reset output",
  note="TPS3808G01 holds low during RUN_PG/warm reset; 1 uF timing capacitor delays release beyond 1 s")

S(99, "GLOBAL_EN", note="enable of the module power tree: the TPS22918 load switch between +5 V and the PMIC; 100 kOhm pull-up to +5 V on the module as on the CM4. Low cuts the PMIC input (lowest-power state); releasing it powers the module up again")
# ---- HDMI0 from the on-module IT66121FN transmitter (LCD controller RGB565 -> HDMI 1.3) ----
for p, c in cm4.items():
    if c.startswith("HDMI0_"):
        S(p, c, func="IT66121FN " + ("TMDS output" if "_TX" in c or "_CLK" in c else "HDMI control line"),
          note={"HDMI0_SDA": "DDC SDA, 1.8 kOhm pull-up to +5 V and ESD diode on the module (as on the CM4)",
                "HDMI0_SCL": "DDC SCL, 1.8 kOhm pull-up to +5 V and ESD diode on the module (as on the CM4)",
                "HDMI0_CEC": "CEC, 27 kOhm pull-up to VDD_3V3 and ESD diode on the module (as on the CM4)",
                "HDMI0_HOTPLUG": "hot-plug detect input, 100 kOhm pull-down and ESD diode on the module (as on the CM4)"}.get(c, "100 ohm differential TMDS pair from the transmitter; the carrier provides the connector"))
# ---- not provided by this module ----
for p, c in cm4.items():
    if p in M: continue
    why = ("Ethernet: no PHY on this module" if c.startswith("Ethernet") else
           "no wireless on this module" if c in ("WL_nDisable", "BT_nDisable") else
           "no HDMI on the AM3354" if c.startswith("HDMI") else
           "no MIPI CSI on the AM3354" if c.startswith("CAM") else
           "no MIPI DSI on the AM3354" if c.startswith("DSI") else
           "no PCIe on the AM3354" if c.startswith("PCIe") else
           "the module's I/O is fixed at 3.3 V; the carrier must tie GPIO_VREF to CM4_3.3V (1.8 V GPIO is not supported)" if c == "GPIO_VREF" else
           "reserved by the CM4 pinout: do not connect" if c == "Reserved" else
           "1.8 V MXL7704 ADC inputs on a CM4; no equivalent" if c.startswith("AnalogIP") else
           "SD 1.8 V signalling is not supported (MMC0 runs at 3.3 V)" if c == "SD_VDD_OVERRIDE" else
           "no on-module EEPROM" if c == "EEPROM_nWP" else
           "no video DAC" if c == "VDAC_COMP" else
           "not supported: the AM3354 boot order is fixed by the SYSBOOT straps (MMC0, SPI0, UART0, USB0); with no bootable SD card the ROM falls through to UART0 and USB0 by itself" if c == "nRPIBOOT" else "not connected")
    S(p, None, note="NC: " + why)
# These carrier pins use fixed-voltage translators; the CPU-side nets stay internal.
for pin in (21, 75, 80, 82, 95, 97):
    old = M[pin]
    M[pin] = dict(old, net=old["net"] + "_OUT", ball=None, mode=None,
                  note="Fixed 3.3 V carrier interface through a level translator. CPU ball " + old["ball"] + "; software: " + old["func"])
# Final implementation notes supersede descriptions of the original baseline.
for pin, entry in M.items():
    if entry['net'] and entry['net'].startswith('GPIO') and entry['net'][4:].isdigit():
        entry['note'] = 'GPIO0-27 common voltage selection: module R_GPIO_3V3 fitted / R_GPIO_1V8 absent matches carrier R5 fitted / R4 absent (3.3 V); reverse both for 1.8 V. Change only while unpowered.'
    if entry['cm4'] == 'GPIO_VREF':
        entry['note'] = 'NC on module: voltage selected manually by matching module and carrier solder selectors. Never fit both selectors on either board.'
    if entry['net'] in ('CM4_3V3','CM4_1V8'):
        entry['note'] = 'Module output to carrier; 600 mA combined across 3.3 V and 1.8 V. Sequenced by supervisors; verify startup/shutdown under actual load on prototype.'
M[36]['note'] = M[35]['note'] = 'I2C0 shared directly with TPS65217 at 0x24; pull-ups follow selected GPIO_IO. HAT devices must match that voltage. TCA9517 serves pins 80/82, not this bus.'
M[92]['note'] = 'Carrier RUN_PG and cold-reset interface, isolated from selected CPU I/O voltage by open-drain buffers; carrier can pull low.'
assert len(M) == 200, len(M)
assert [p for p in M if M[p]["net"] == "GND"] == [p for p, c in cm4.items() if c == "GND"]
signals = sorted({v["net"]: v["ball"] for v in M.values() if v["ball"]}.items())
json.dump({"pins": {str(k): v for k, v in sorted(M.items())}, "signals": [{"name": n, "ball": b} for n, b in signals] + [{"name": "VIN_5V", "ball": "P15"}]}, open(D + "/cm4-map.json", "w"), indent=1)
fab = sys.argv[1] if len(sys.argv) > 1 else D + "/../fab"
os.makedirs(fab, exist_ok=True)
with open(fab + "/cm4-pinmap.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["cm4_pin", "connector", "cm4_signal", "module_net", "am3354_ball", "am3354_pad", "mux_mode", "function", "note"])
    for p in sorted(M):
        v = M[p]; w.writerow([p, "J1" if p <= 100 else "J2", v["cm4"], v["net"] or "NC", v["ball"] or "", mux[v["ball"]]["pad"] if v["ball"] else "", "" if v["mode"] is None else v["mode"], v["func"], v["note"]])
from collections import Counter
print("pins", len(M), Counter("NC" if v["net"] is None else "GND" if v["net"] == "GND" else "power" if v["net"] in ("VIN_5V", "CM4_3V3", "CM4_1V8", "GLOBAL_EN") else "signal" for v in M.values()), "signals", len(signals) + 1)
