# HDMI additions (MS7210 on a tab south of J2): parts, lands (from the JLCPCB/EasyEDA footprints imported with
# `tsci import --jlcpcb --use-exact-footprint`, module/imports/*.tsx), placements in board coordinates and nets.
import math, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
IMP = os.path.join(os.path.dirname(HERE), "imports")

# board outline: the CM4 55 x 40 mm plus a tab south of J2 over the CM4IO's free area (no carrier part within
# x -20..27.5, y -20..-34 in this frame; cm4io: J2 jumper header from x -21.2, J9 from y -35.4)
TAB = (-20.0, -30.4, 6.0, -20.0)
OUTLINE = [(-27.5, 20.0), (27.5, 20.0), (27.5, -20.0), (TAB[2], -20.0), (TAB[2], TAB[1]), (TAB[0], TAB[1]), (TAB[0], -20.0), (-27.5, -20.0)]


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


CX, CY = -9.0, -24.3  # MS7210, bottom side, 270 deg: TMDS row north under J2's HDMI pads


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
PARTS = {
    "U_HDMI": ("MS7210", "MS7210", CX, CY, 270, "bottom", hd_nets()),
    # 1.2 V for the transmitter's DVDD12/AVDD12 from VDD_3V3
    "U_HDMI_1V2": ("TLV75512PDRVR", "TLV75512_DRV", -18.3, -21.6, 0, "bottom", {"pin1": "HDMI_1V2", "pin3": "GND", "pin4": "VDD_3V3", "pin6": "VDD_3V3", "pin7": "GND"}),
    "C_HDMI_1V2_IN": ("C1U_0402", "C0402", -17.0, -28.2, 0, "bottom", {"pin1": "VDD_3V3", "pin2": "GND"}),
    "C_HDMI_1V2_OUT": ("C2U2_0402", "C0402", -17.0, -23.8, 0, "bottom", {"pin1": "HDMI_1V2", "pin2": "GND"}),
    # supply-pin bypass, 100 nF next to each supply pin: west pins 1/8/13 on the bottom beside the lands, the north and
    # east supply pins on the top side above their in-pad vias
    "C_HDMI_P1": ("C100N_0201", "C0201", -14.55, CY - 3.75, 0, "bottom", {"pin1": "GPIO_IO", "pin2": "GND"}),
    "C_HDMI_P8": ("C100N_0201", "C0201", -14.55, CY - 0.25, 0, "bottom", {"pin1": "HDMI_1V2", "pin2": "GND"}),
    "C_HDMI_P13": ("C100N_0201", "C0201", -14.55, CY + 2.25, 0, "bottom", {"pin1": "VDD_3V3", "pin2": "GND"}),
    "C_HDMI_P18": ("C100N_0402", "C0402", -13.4, -20.85, 180, "top", {"pin1": "HDMI_1V2", "pin2": "GND"}),
    "C_HDMI_P19": ("C100N_0402", "C0402", -10.2, -20.85, 180, "top", {"pin1": "VDD_3V3", "pin2": "GND"}),
    "C_HDMI_P23": ("C100N_0402", "C0402", -8.6, -20.85, 180, "top", {"pin1": "HDMI_1V2", "pin2": "GND"}),
    "C_HDMI_P28": ("C100N_0402", "C0402", -7.0, -20.85, 180, "top", {"pin1": "HDMI_1V2", "pin2": "GND"}),
    "C_HDMI_P34": ("C100N_0402", "C0402", -3.27, -21.05, 180, "bottom", {"pin1": "GPIO_IO", "pin2": "GND"}),
    "C_HDMI_P35": ("C100N_0402", "C0402", -3.27, -21.85, 180, "bottom", {"pin1": "HDMI_1V2", "pin2": "GND"}),
    "R_HDMI_REXT": ("R5K6_0402", "R0402", -11.8, -20.85, 180, "top", {"pin1": "HDMI_REXT", "pin2": "GND"}),
    # CM4 HDMI0 control lines: the module's own pull resistors and ESD as on the CM4 (datasheet pins 151/153/199/200)
    "D_HDMI_SCL": ("PESD5V0S1UL", "PESD", -15.5, -25.0, 90, "top", {"pin1": "HDMI0_SCL", "pin2": "GND"}),
    "D_HDMI_SDA": ("PESD5V0S1UL", "PESD", -17.5, -25.0, 90, "top", {"pin1": "HDMI0_SDA", "pin2": "GND"}),
    "D_HDMI_HPD": ("PESD5V0S1UL", "PESD", -15.5, -27.5, 90, "top", {"pin1": "HDMI0_HOTPLUG", "pin2": "GND"}),
    "D_HDMI_CEC": ("PESD5V0S1UL", "PESD", -17.5, -27.5, 90, "top", {"pin1": "HDMI0_CEC", "pin2": "GND"}),
    "R_HDMI_SCL_PU": ("R1K8_0402", "R0402", -16.5, -25.0, 90, "top", {"pin1": "HDMI0_SCL", "pin2": "VIN_5V"}),
    "R_HDMI_SDA_PU": ("R1K8_0402", "R0402", -18.5, -25.0, 90, "top", {"pin1": "HDMI0_SDA", "pin2": "VIN_5V"}),
    "R_HDMI_HPD_PD": ("R100K_0402", "R0402", -16.5, -27.5, 90, "top", {"pin1": "HDMI0_HOTPLUG", "pin2": "GND"}),
    "R_HDMI_CEC_PU": ("R27K_0402", "R0402", -18.6, -27.5, 90, "top", {"pin1": "HDMI0_CEC", "pin2": "VDD_3V3"}),
    # host side (GPIO_IO domain): bit-banged I2C and reset on balls V6..V8 (GPIO mode), reset held low
    # until Linux releases it
    "R_HDMI_I2C_SDA_PU": ("R4K7_0402", "R0402", -1.5, -22.0, 90, "top", {"pin1": "HDMI_I2C_SDA", "pin2": "GPIO_IO"}),
    "R_HDMI_I2C_SCL_PU": ("R4K7_0402", "R0402", -0.5, -22.0, 90, "top", {"pin1": "HDMI_I2C_SCL", "pin2": "GPIO_IO"}),
    "R_HDMI_RST_PD": ("R10K_0402", "R0402", 1.5, -22.0, 90, "top", {"pin1": "HDMI_RST_N", "pin2": "GND"}),
}
# boot-strap pull resistors moved off the AM3354 fanout onto their LCD lines in the tab: their ground/IO vias and
# the SYSBOOT2 bottom run under the ball field leave room for the escapes of LCD_DATA6/10, LCD_HSYNC and LCD_VSYNC
# (straps are DC: the resistor may sit anywhere on the line)
MOVED = {"R_SYSBOOT2": (2.6, -22.0, 90, "top"), "R_SYSBOOT6": (3.3, -22.0, 90, "top"),
         "R_SYSBOOT7": (4.0, -22.0, 90, "top"), "R_SYSBOOT10": (4.7, -22.0, 90, "top"),
         "R_SYSBOOT13": (2.6, -23.4, 90, "top"), "R_SYSBOOT14": (3.3, -23.4, 90, "top"), "R_SYSBOOT15": (4.0, -23.4, 90, "top"),
         "R_SYSBOOT12": (4.7, -23.4, 90, "top"),
         # the last two strap resistors under the processor's south edge go to the tab too (their 4 vias were the escape
         # pocket's only free via sites)
         "R_SYSBOOT3": (5.4, -22.0, 90, "top"), "R_SYSBOOT11": (5.4, -23.4, 90, "top"),
         # DDR bypass capacitor under the processor moved 0.6 mm south (same balls, same VDDS_DDR / GND pair): its two
         # via-in-pad vias sealed the pocket south of balls T3/U3/T4/U4 on every layer
         "C_HS_CPU_T18": (0.2, -9.75, 0, "bottom"),
         # the CM4 1.8 V supervisor and its capacitor go next to the 1.8 V test load (R_CARRIER_DUMP): the published
         # 1.8 V sense strip along the processor's south edge is crossed by the LCD bus to the tab on every layer
         "U_CM4_PG1": (11.8, -12.7, 90, "top"), "C_CM4_PG1": (12.6, -15.1, 0, "top"),
         # bank-2 bulk capacitor beside the intact PMIC_LDO2 strip (its old strip piece is cut off by the LCD bus)
         "C_BANK2_BULK": (5.25, -13.95, 180, "bottom")}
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
