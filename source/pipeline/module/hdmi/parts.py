# HDMI additions (MS7210 on a tab south of J2): parts, lands (from the JLCPCB/EasyEDA footprints imported with
# `tsci import --jlcpcb --use-exact-footprint`, module/imports/*.tsx), placements in board coordinates and nets.
import math, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
IMP = os.path.join(os.path.dirname(HERE), "imports")

# board outline: the plain CM4 55 x 40 mm rectangle. Nothing may extend past it (check-carrier.py). The first
# HDMI attempt used a tab south of J2 (TAB below); it is rejected and kept only for reference.
TAB = (-20.0, -30.4, 6.0, -20.0)
OUTLINE = [(-27.5, 20.0), (27.5, 20.0), (27.5, -20.0), (-27.5, -20.0)]


def imported(fname):
    """pads {pin: (x, y, w, h)} of an imported footprint (pill lands as their rectangles)"""
    s = open(os.path.join(IMP, fname)).read()
    out = {}
    for m in re.finditer(r'smtpad portHints=\{\["(pin\d+)"\]\} pcbX="([-\d.]+)mm" pcbY="([-\d.]+)mm" width="([-\d.]+)mm" height="([-\d.]+)mm"', s):
        out[m.group(1)] = tuple(float(m.group(k)) for k in range(2, 6))
    return out


def two(px, w, h):
    return {"pin1": (-px, 0.0, w, h), "pin2": (px, 0.0, w, h)}


FP = {
    "MS7210": imported("MS7210.tsx"),
    "TLV75512": imported("TLV75512PDBVR.tsx"),
    "TLV75512_DRV": imported("TLV75512PDRVR.tsx"),  # WSON-6 2x2 mm, 0.8 mm tall: fits the 1.5 mm underside gap
    "PESD": imported("PESD5V0S1UL_315.tsx"),
    "R0402": two(0.4328, 0.5657, 0.54),
    "C0402": two(0.4201, 0.5, 0.54),
    "C0201": two(0.2743, 0.3684, 0.324),
    "R0201": two(0.2416, 0.3031, 0.324),  # measured on the rendered R1K8_0201
    "C0603": {"pin1": (-0.7, 0, 0.8, 0.9), "pin2": (0.7, 0, 0.8, 0.9)},  # measured on the published C10U_0603
    # TPS3808 supervisor, SOT-23-6 (lands measured on the published board: 0.95 mm pitch, rows 2.7 mm apart)
    "SOT23_6": {"pin1": (1.35, -0.95, 1.1, 0.6), "pin2": (1.35, 0, 1.1, 0.6), "pin3": (1.35, 0.95, 1.1, 0.6),
                "pin4": (-1.35, 0.95, 1.1, 0.6), "pin5": (-1.35, 0, 1.1, 0.6), "pin6": (-1.35, -0.95, 1.1, 0.6)},
}


def pads_of(fp, x, y, rot, layer="top"):
    """absolute land rectangles {pin: (cx, cy, w, h)}; a bottom part is mirrored in x before it is turned, as
    tscircuit renders it (checked on the MS7210: bottom, 270 deg -> pin 21 at (-1.75, +4.47))"""
    r = math.radians(rot); c, s = round(math.cos(r)), round(math.sin(r))
    out = {}
    for pin, (px, py, w, h) in FP[fp].items():
        if layer == "bottom": px = -px
        ax, ay = x + px * c - py * s, y + px * s + py * c
        ww, hh = (w, h) if rot % 180 == 0 else (h, w)
        out[pin] = (round(ax, 4), round(ay, 4), ww, hh)
    return out


CX, CY = -17.3, -14.0  # MS7210, top side, 0 deg, south-west corner: TMDS lands (east) face J2's HDMI pads


def hd_nets():
    n = {f"pin{i}": "GND" for i in list(range(2, 8)) + [32, 41, 42, 43, 50, 52, 59, 60, 61, 65]}
    n.update({"pin1": "GPIO_IO", "pin34": "GPIO_IO", "pin13": "VDD_3V3", "pin19": "VDD_3V3"})
    n.update({f"pin{i}": "HDMI_1V2" for i in (8, 18, 23, 28, 35)})
    n.update({"pin11": "HDMI_I2C_SDA", "pin12": "HDMI_I2C_SCL", "pin14": "HDMI0_HOTPLUG",
              "pin15": "HDMI0_SDA", "pin16": "HDMI0_SCL", "pin17": "HDMI0_CEC", "pin20": "HDMI_REXT", "pin33": "HDMI_RST_N"})
    n.update({"pin21": "HDMI0_CLK_N", "pin22": "HDMI0_CLK_P", "pin24": "HDMI0_TX0_N", "pin25": "HDMI0_TX0_P",
              "pin26": "HDMI0_TX1_N", "pin27": "HDMI0_TX1_P", "pin29": "HDMI0_TX2_N", "pin30": "HDMI0_TX2_P"})
    # RGB565 from the AM3354 LCD controller: LCD_DATA[15:11] -> R7..R3 (D23..D19), [10:5] -> G7..G2 (D15..D10),
    # [4:0] -> B7..B3 (D7..D3); LCD_DATA[n] is the SYSBOOT[n] strap net. Unused low bits grounded (datasheet).
    R = {36: 15, 37: 14, 38: 13, 39: 12, 40: 11}; G = {44: 10, 45: 9, 46: 8, 47: 7, 48: 6, 49: 5}; B = {53: 4, 54: 3, 55: 2, 57: 1, 58: 0}
    for d in (R, G, B):
        for pin, k in d.items(): n[f"pin{pin}"] = f"SYSBOOT{k}"
    n.update({"pin51": "LCD_PCLK", "pin62": "LCD_DE", "pin63": "LCD_HSYNC", "pin64": "LCD_VSYNC"})
    # NC pins 9, 31, 56 (MS7210 datasheet: do not connect)
    return n


# name: (plan part type, footprint, x, y, rot, layer, nets)
# The transmitter sits on the top side in the south-west corner (x -22.15..-12.45, y -18.85..-9.15 over its lands);
# its supply bypass, regulator and REXT are on the bottom under it, where the VIN_5V loop used to run.
PARTS = {
    "U_HDMI": ("MS7210", "MS7210", CX, CY, 0, "top", hd_nets()),
    # 1.2 V for the transmitter's DVDD12/AVDD12 from VDD_3V3
    "U_HDMI_1V2": ("TLV75512PDRVR", "TLV75512_DRV", -19.0, -13.2, 0, "bottom", {"pin1": "HDMI_1V2", "pin3": "GND", "pin4": "VDD_3V3", "pin6": "VDD_3V3", "pin7": "GND"}),
    "C_HDMI_1V2_IN": ("C1U_0402", "C0402", -20.9, -13.2, 90, "bottom", {"pin1": "VDD_3V3", "pin2": "GND"}),
    "C_HDMI_1V2_OUT": ("C2U2_0402", "C0402", -19.0, -11.4, 0, "bottom", {"pin1": "HDMI_1V2", "pin2": "GND"}),
    # supply-pin bypass, 100 nF under each supply land on the bottom
    "C_HDMI_P1": ("C100N_0201", "C0201", -21.0501, -18.2007, 270, "bottom", {"pin1": "GPIO_IO", "pin2": "GND"}),
    "C_HDMI_P8": ("C100N_0201", "C0201", -17.5499, -18.2007, 270, "bottom", {"pin1": "HDMI_1V2", "pin2": "GND"}),
    "C_HDMI_P13": ("C100N_0201", "C0201", -15.0501, -18.2007, 270, "bottom", {"pin1": "VDD_3V3", "pin2": "GND"}),
    "C_HDMI_P18": ("C100N_0201", "C0201", -13.0993, -17.2499, 0, "bottom", {"pin1": "HDMI_1V2", "pin2": "GND"}),
    "C_HDMI_P19": ("C100N_0201", "C0201", -13.0993, -16.7501, 0, "bottom", {"pin1": "VDD_3V3", "pin2": "GND"}),
    "C_HDMI_P23": ("C100N_0402", "C0402", -13.2451, -14.7501, 0, "bottom", {"pin1": "HDMI_1V2", "pin2": "GND"}),
    "C_HDMI_P28": ("C100N_0402", "C0402", -13.2451, -12.2499, 0, "bottom", {"pin1": "HDMI_1V2", "pin2": "GND"}),
    "C_HDMI_P34": ("C100N_0201", "C0201", -14.0501, -9.7993, 90, "bottom", {"pin1": "GPIO_IO", "pin2": "GND"}),
    "C_HDMI_P35": ("C100N_0201", "C0201", -14.5499, -9.7993, 90, "bottom", {"pin1": "HDMI_1V2", "pin2": "GND"}),
    "R_HDMI_REXT": ("R5K6_0402", "R0402", -13.8, -15.85, 0, "bottom", {"pin1": "HDMI_REXT", "pin2": "GND"}),
    # CM4 HDMI0 control lines: pull resistors and ESD as on the CM4, next to their J2 pins (placed clear of every land and body)
    "D_HDMI_SCL": ("PESD5V0S1UL", "PESD", -12.25, -19.3, 0, "bottom", {"pin1": "HDMI0_SCL", "pin2": "GND"}),
    "D_HDMI_SDA": ("PESD5V0S1UL", "PESD", -11.75, -14.8, 0, "bottom", {"pin1": "HDMI0_SDA", "pin2": "GND"}),
    "D_HDMI_HPD": ("PESD5V0S1UL", "PESD", -4.75, -14.55, 90, "bottom", {"pin1": "HDMI0_HOTPLUG", "pin2": "GND"}),
    "D_HDMI_CEC": ("PESD5V0S1UL", "PESD", -3.5, -13.3, 0, "bottom", {"pin1": "HDMI0_CEC", "pin2": "GND"}),
    "R_HDMI_SCL_PU": ("R1K8_0402", "R0402", -13.5, -18.55, 90, "bottom", {"pin1": "HDMI0_SCL", "pin2": "VIN_5V"}),
    "R_HDMI_SDA_PU": ("R1K8_0402", "R0402", -12.25, -13.8, 0, "bottom", {"pin1": "HDMI0_SDA", "pin2": "VIN_5V"}),
    "R_HDMI_HPD_PD": ("R100K_0402", "R0402", -5.5, -14.3, 90, "bottom", {"pin1": "HDMI0_HOTPLUG", "pin2": "GND"}),
    "R_HDMI_CEC_PU": ("R27K_0402", "R0402", -1.25, -16.8, 90, "top", {"pin1": "HDMI0_CEC", "pin2": "VDD_3V3"}),
    # host side (GPIO_IO domain): bit-banged I2C and reset on balls V6..V8 (GPIO mode), reset held low until Linux
    # releases it; beside the processor's south-west corner
    "R_HDMI_I2C_SDA_PU": ("R4K7_0402", "R0402", -11.2, -12.0, 90, "top", {"pin1": "HDMI_I2C_SDA", "pin2": "GPIO_IO"}),
    "R_HDMI_I2C_SCL_PU": ("R4K7_0402", "R0402", -10.4, -12.0, 90, "top", {"pin1": "HDMI_I2C_SCL", "pin2": "GPIO_IO"}),
    "R_HDMI_RST_PD": ("R10K_0402", "R0402", -9.6, -12.0, 90, "top", {"pin1": "HDMI_RST_N", "pin2": "GND"}),
}
# moved parts: the bank-2 bulk capacitor leaves the transmitter's corner for the bottom beside the intact
# PMIC_LDO2 strip (as in the first attempt)
MOVED = {"C_BANK2_BULK": (5.25, -13.95, 180, "bottom"),
         # DDR bypass capacitor under the processor moved 0.6 mm south (same balls, same VDDS_DDR / GND pair): its two
         # via-in-pad vias sealed the pocket south of balls T3/U3/T4/U4 on every layer
         "C_HS_CPU_T18": (0.2, -9.75, 0, "bottom"),
         # boot-strap pull resistors moved off the AM3354 fanout onto their LCD lines, in a row between the processor's
         # south-west corner and the transmitter, on the bottom mid-way (straps are DC: the resistor may sit anywhere on the line)
         "R_SYSBOOT2": (-5.5, -12.4, 90, "bottom"),
         "R_SYSBOOT3": (-6.25, -12.4, 90, "bottom"),
         "R_SYSBOOT6": (-4.75, -12.4, 90, "bottom"),
         "R_SYSBOOT7": (-5.5, -11.4, 0, "bottom"),
         "R_SYSBOOT10": (-6.5, -13.4, 0, "bottom"),
         "R_SYSBOOT11": (-4.0, -12.4, 90, "bottom"),
         "R_SYSBOOT12": (-6.25, -11.15, 90, "bottom"),
         "R_SYSBOOT13": (-4.25, -11.4, 0, "bottom"),
         "R_SYSBOOT14": (-5.25, -10.65, 0, "bottom"),
         "R_SYSBOOT15": (-6.5, -14.15, 0, "bottom")}
# strap nets whose local escapes (traces and mid-route vias; the ball vias stay) go with their resistor: they cross
# the only via sites south of balls V5..V9 (LCD_PCLK and the transmitter's control lines)
LIFT_NETS = {"SYSBOOT12", "SYSBOOT13", "SYSBOOT14", "SYSBOOT15"}
FP_OF_PART = {"R1K8_0201": "R0201", "C100N_0402": "C0402", "RESET_TPS3808_G18": "SOT23_6", "C10U_0603": "C0603"}

# the transmitter's control lines are plain GPIOs on balls V6..V9 (GPMC pins, GPIO_IO domain); which ball carries which
# line is free, chosen for an uncrossed escape between LCD_PCLK (V5) and the oscillator (V10)
import os as _os
# the interrupt output (pin 10) is left open: no escape was left for a fourth line between LCD_PCLK and the
# oscillator; the driver polls the transmitter's status (hot-plug, interrupt flags) over I2C
CTRL_BALLS = dict(zip(("V6", "V7", "V8"), _os.environ.get("HDMI_CTRL", "HDMI_I2C_SDA,HDMI_I2C_SCL,HDMI_RST_N").split(",")))
