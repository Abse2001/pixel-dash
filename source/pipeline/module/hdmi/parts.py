# HDMI additions: parts, footprints (local, rotation 0, +y north), placements (board coordinates) and netlist.
import math

# ---------- footprints: pin -> (x, y, w, h) ----------
def two(px, w, h):
    return {"pin1": (-px, 0.0, w, h), "pin2": (px, 0.0, w, h)}

FP = {
    "C0201": two(0.2743, 0.3684, 0.324),
    "R0201": two(0.2416, 0.3031, 0.324),
    "C0402": two(0.4201, 0.5, 0.54),
    "R0402": two(0.4328, 0.5657, 0.54),
    "C0603": two(0.7, 0.8, 0.9),
    "SOT23_5": {"pin1": (1.3001, -0.95, 1.1, 0.6), "pin2": (1.3001, 0.0, 1.1, 0.6), "pin3": (1.3001, 0.95, 1.1, 0.6),
                "pin4": (-1.3001, 0.95, 1.1, 0.6), "pin5": (-1.3001, -0.95, 1.1, 0.6)},
    "SOT23_6": {"pin1": (1.35, -0.95, 1.1, 0.6), "pin2": (1.35, 0.0, 1.1, 0.6), "pin3": (1.35, 0.95, 1.1, 0.6),
                "pin4": (-1.35, 0.95, 1.1, 0.6), "pin5": (-1.35, 0.0, 1.1, 0.6), "pin6": (-1.35, -0.95, 1.1, 0.6)},
    "WSON6_2x2": {"pin1": (-0.975, 0.65, 0.45, 0.3), "pin2": (-0.975, 0.0, 0.45, 0.3), "pin3": (-0.975, -0.65, 0.45, 0.3),
                  "pin4": (0.975, -0.65, 0.45, 0.3), "pin5": (0.975, 0.0, 0.45, 0.3), "pin6": (0.975, 0.65, 0.45, 0.3),
                  "pin7": (0.0, 0.0, 1.0, 1.6)},
}
# IT66121FN: datasheet (rev 0.99 fig. 17) body 9.00 +-0.10, terminal b 0.18-0.30, L 0.30-0.50, e 0.50, EP 3.58/3.78/3.98.
# Lands 0.25 x 0.75 from 3.95 to 4.70 (0.20 mm toe beyond the 4.50 mm body edge, heel inside the shortest terminal).
# Exposed-pad land: full 3.78 mm wide, shortened on its north side to y = -0.645 +- 1.245 so that it keeps 0.5 mm from
# the DDR VREF divider vias; package EP (max 3.98) still overlaps the land on three sides.
def it66121():
    out = {}
    PADL, PADW, PIN0, PITCH, INNER = 0.75, 0.25, 3.75, 0.5, 3.95
    c = INNER + PADL / 2
    for n in range(1, 65):
        if n <= 16: x, y, w, h = -c, PIN0 - PITCH * (n - 1), PADL, PADW
        elif n <= 32: x, y, w, h = -PIN0 + PITCH * (n - 17), -c, PADW, PADL
        elif n <= 48: x, y, w, h = c, -PIN0 + PITCH * (n - 33), PADL, PADW
        else: x, y, w, h = PIN0 - PITCH * (n - 49), c, PADW, PADL
        out[f"pin{n}"] = (round(x, 4), round(y, 4), w, h)
    out["pin65"] = (0.0, -0.645, 3.78, 2.49)
    return out
FP["QFN64_IT66121"] = it66121()

def pads_of(fp, x, y, rot):
    """absolute pad rectangles {pin: (cx, cy, w, h)} for a footprint at (x, y), rotation in degrees CCW (multiples of 90)"""
    r = math.radians(rot); c, s = round(math.cos(r)), round(math.sin(r))
    out = {}
    for pin, (px, py, w, h) in FP[fp].items():
        ax, ay = x + px * c - py * s, y + px * s + py * c
        ww, hh = (w, h) if rot % 180 == 0 else (h, w)
        out[pin] = (round(ax, 4), round(ay, 4), ww, hh)
    return out

# ---------- parts ----------
# name: (plan part type, footprint, x, y, rot, layer, nets)
CX, CY = -9.0, -13.55
HD = {}
def hd_nets():
    n = {f"pin{i}": "GND" for i in list(range(2, 8)) + [32, 41, 42, 43, 50, 52, 59, 60, 61, 65]}
    n.update({"pin1": "GPIO_IO", "pin34": "GPIO_IO", "pin9": "VDD_3V3", "pin13": "VDD_3V3", "pin19": "VDD_3V3"})
    n.update({f"pin{i}": "HDMI_1V2" for i in (8, 18, 23, 28, 35, 56)})
    n.update({"pin10": "HDMI_INT_N", "pin11": "HDMI_I2C_SDA", "pin12": "HDMI_I2C_SCL", "pin14": "HDMI0_HOTPLUG",
              "pin15": "HDMI0_SDA", "pin16": "HDMI0_SCL", "pin17": "HDMI0_CEC", "pin20": "HDMI_REXT", "pin31": "HDMI_ENTEST",
              "pin33": "HDMI_RST_N"})
    n.update({"pin21": "HDMI0_CLK_N", "pin22": "HDMI0_CLK_P", "pin24": "HDMI0_TX0_N", "pin25": "HDMI0_TX0_P",
              "pin26": "HDMI0_TX1_N", "pin27": "HDMI0_TX1_P", "pin29": "HDMI0_TX2_N", "pin30": "HDMI0_TX2_P"})
    # RGB565 from the AM3354 LCD controller: LCD_DATA[15:11] -> R7..R3 (D23..D19), [10:5] -> G7..G2 (D15..D10),
    # [4:0] -> B7..B3 (D7..D3); LCD_DATA[n] is the SYSBOOT[n] strap net. Unused low bits grounded (datasheet tables).
    R = {36: 15, 37: 14, 38: 13, 39: 12, 40: 11}; G = {44: 10, 45: 9, 46: 8, 47: 7, 48: 6, 49: 5}; B = {53: 4, 54: 3, 55: 2, 57: 1, 58: 0}
    for d in (R, G, B):
        for pin, k in d.items(): n[f"pin{pin}"] = f"SYSBOOT{k}"
    n.update({"pin51": "LCD_PCLK", "pin62": "LCD_DE", "pin63": "LCD_HSYNC", "pin64": "LCD_VSYNC"})
    assert len(n) == 65, len(n)
    return n

PARTS = {
    "U_HDMI": ("IT66121FN", "QFN64_IT66121", CX, CY, 0, "top", hd_nets()),
    # 1.2 V for the transmitter core, PLL and front end (about 40 mA) from VDD_3V3
    "U_HDMI_1V2": ("LDO_TLV75512", "SOT23_5", -17.25, -12.0, 0, "top", {"pin1": "VDD_3V3", "pin2": "GND", "pin3": "VDD_3V3", "pin5": "HDMI_1V2"}),
    "C_HDMI_1V2_IN": ("C1U_0402", "C0402", -15.45, -10.6, 0, "top", {"pin1": "VDD_3V3", "pin2": "GND"}),
    "C_HDMI_1V2_OUT": ("C2U2_0402", "C0402", -18.55, -14.3, 270, "top", {"pin1": "HDMI_1V2", "pin2": "GND"}),
    # supply-pin bypass, 100 nF 0201 at each supply pin
    "C_HDMI_P1": ("C100N_0201", "C0201", -14.30, -9.80, 180, "top", {"pin1": "GPIO_IO", "pin2": "GND"}),
    "C_HDMI_P8": ("C100N_0201", "C0201", -14.30, -13.30, 180, "top", {"pin1": "HDMI_1V2", "pin2": "GND"}),
    "C_HDMI_P9": ("C100N_0201", "C0201", -14.30, -13.80, 180, "top", {"pin1": "VDD_3V3", "pin2": "GND"}),
    "C_HDMI_P13": ("C100N_0201", "C0201", -14.30, -15.80, 180, "top", {"pin1": "VDD_3V3", "pin2": "GND"}),
    "C_HDMI_P18": ("C100N_0201", "C0201", -12.40, -19.15, 270, "top", {"pin1": "HDMI_1V2", "pin2": "GND"}),
    "R_HDMI_REXT": ("R5K6_0201", "R0201", -11.25, -19.15, 270, "top", {"pin1": "HDMI_REXT", "pin2": "GND"}),
    # HDMI control-line protection and the CM4's own pull-ups/pull-down (datasheet pins 151/153/199/200), bottom side
    # beside J2's west end: ESD diode (cathode on the line) and the resistor of each line
    "D_HDMI_SCL": ("ESD_PESD5V0S1UL", "R0402", -15.2, -15.5, 90, "bottom", {"pin1": "HDMI0_SCL", "pin2": "GND"}),
    "R_HDMI_SCL_PU": ("R1K8_0402", "R0402", -16.1, -15.5, 90, "bottom", {"pin1": "HDMI0_SCL", "pin2": "VIN_5V"}),
    "D_HDMI_SDA": ("ESD_PESD5V0S1UL", "R0402", -17.0, -15.5, 90, "bottom", {"pin1": "HDMI0_SDA", "pin2": "GND"}),
    "R_HDMI_SDA_PU": ("R1K8_0402", "R0402", -17.9, -15.5, 90, "bottom", {"pin1": "HDMI0_SDA", "pin2": "VIN_5V"}),
    "D_HDMI_HPD": ("ESD_PESD5V0S1UL", "R0402", -18.8, -15.5, 90, "bottom", {"pin1": "HDMI0_HOTPLUG", "pin2": "GND"}),
    "R_HDMI_HPD_PD": ("R100K_0402", "R0402", -19.7, -15.5, 90, "bottom", {"pin1": "HDMI0_HOTPLUG", "pin2": "GND"}),
    "D_HDMI_CEC": ("ESD_PESD5V0S1UL", "R0402", -20.6, -15.5, 90, "bottom", {"pin1": "HDMI0_CEC", "pin2": "GND"}),
    "R_HDMI_CEC_PU": ("R27K_0201", "R0201", -21.45, -15.5, 90, "bottom", {"pin1": "HDMI0_CEC", "pin2": "VDD_3V3"}),
    # host-side pull-ups/-down (GPIO_IO domain): bit-banged I2C on GPMC_AD1/AD5, interrupt on GPMC_CSn2, reset on
    # GPMC_CSn0 held low until Linux releases it
    "R_HDMI_I2C_SDA_PU": ("R4K7_0201", "R0201", -16.1, -14.6, 0, "top", {"pin1": "HDMI_I2C_SDA", "pin2": "GPIO_IO"}),
    "R_HDMI_I2C_SCL_PU": ("R4K7_0201", "R0201", -16.1, -15.1, 0, "top", {"pin1": "HDMI_I2C_SCL", "pin2": "GPIO_IO"}),
    "R_HDMI_INT_PU": ("R10K_0201", "R0201", -16.1, -14.1, 0, "top", {"pin1": "HDMI_INT_N", "pin2": "GPIO_IO"}),
    "R_HDMI_RST_PD": ("R10K_0201", "R0201", -3.85, -12.6, 90, "top", {"pin1": "HDMI_RST_N", "pin2": "GND"}),
    "R_HDMI_ENTEST": ("R4K7_0201", "R0201", -4.6, -19.25, 0, "top", {"pin1": "HDMI_ENTEST", "pin2": "GND"}),
}

# moved parts (same nets as on the published board)
MOVED = {
    "U_GPIO_1V8": (-2.75, -17.4, 0, "top"),
    "C_GPIO_LDO_OUT": (-2.75, -19.15, 0, "top"),
    "C_GPIO_LDO_IN": (-0.6, -18.95, 0, "top"),
    "U_CM4_PG1": (-20.6, -11.0, 90, "top"),
    "C_CM4_PG1": (-22.3, -11.0, 90, "top"),
    "C_BANK2_BULK": (-16.9, -17.0, 0, "top"),
}
FP_OF_PART = {"C100N_0402": "C0402", "C1U_0402": "C0402", "C2U2_0402": "C0402", "C4U7_0402": "C0402", "C10U_0603": "C0603",
              "R10K_0402": "R0402", "R100K_0402": "R0402", "R4K7_0402": "R0402", "R1K8_0402": "R0402", "C100N_0201": "C0201",
              "R1K8_0201": "R0201", "R10K_0201": "R0201", "RESET_TPS3808_G18": "SOT23_6", "LDO_GPIO_1V8": "WSON6_2x2"}
