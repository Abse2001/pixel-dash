# Stage 2 inputs: hand-placed copper at the transmitter (TMDS stubs from J2's pads straight into the MS7210's north
# lands on the bottom side, exposed-pad ground vias, ground ties of the unused inputs) and the connection list for
# the negotiated router (negotiate.py). Board coordinates.
import os, sys
from shapely.geometry import Point, LineString
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from design import edited, LAY
from parts import PARTS, MOVED, CX, CY, pads_of, CTRL_BALLS
BALL = {n: b for b, n in CTRL_BALLS.items()}

HERE = os.path.dirname(os.path.abspath(__file__))
L = {n: k for k, n in enumerate(LAY)}
FIXED = []
CIRCUIT = os.path.join(HERE, "../../../../index.circuit.json")
_D = {}


def edited_cache():
    if "D" not in _D: _D["D"] = edited(CIRCUIT)
    return _D["D"]


def T(net, layer, pts, w=0.1):
    FIXED.append(dict(kind="trace", net=net, layer=layer, pts=[(round(x, 4), round(y, 4)) for x, y in pts], w=w))


def V(net, x, y):
    FIXED.append(dict(kind="via", net=net, x=round(x, 4), y=round(y, 4)))


NETS = PARTS["U_HDMI"][6]
HP = pads_of("MS7210", CX, CY, 270, "bottom")  # pin -> (x, y, w, h)


def inner_end(pin, d=0.05):
    """point just inside a land at its end nearer the package centre, and the outward direction"""
    x, y, w, h = HP[pin]
    if w > h:  # west/east row
        s = 1 if x < CX else -1
        return (x + s * (w / 2 - d), y), (s, 0)
    s = 1 if y < CY else -1
    return (x, y + s * (h / 2 - d)), (0, s)


def outer_end(pin, d=0.05):
    x, y, w, h = HP[pin]
    if w > h:
        s = -1 if x < CX else 1
        return (x + s * (w / 2 - d), y)
    s = -1 if y < CY else 1
    return (x, y + s * (h / 2 - d))


# ---- TMDS: J2's south-row HDMI pads (bottom, outer end at y -18.65) straight into the transmitter's north lands ----
J2X = {"HDMI0_CLK_N": -10.3, "HDMI0_CLK_P": -9.9, "HDMI0_TX0_N": -9.1, "HDMI0_TX0_P": -8.7, "HDMI0_TX1_N": -7.9,
       "HDMI0_TX1_P": -7.5, "HDMI0_TX2_N": -6.7, "HDMI0_TX2_P": -6.3}
for n in (21, 22, 24, 25, 26, 27, 29, 30):
    net = NETS[f"pin{n}"]
    ox, oy = outer_end(f"pin{n}")
    T(net, "bottom", [(J2X[net], -18.55), (J2X[net], -18.8), (ox, oy + 0.15), (ox, oy)])
# ---- exposed pad: 5 x 5 ground vias ----
for i in range(5):
    for j in range(5):
        V("GND", CX - 2.4 + 1.2 * i, CY - 2.4 + 1.2 * j)
# ---- filled vias in the lands of CEC (pin 17), DVDD12 (pin 18) and AVDD33 (pin 19): the only exit of the north-west corner is shared
# otherwise (the lane between the west lands and the exposed pad); via-in-pad is the board's filled/capped process ----
for n in (17, 18, 19):
    x, y, w, h = HP[f"pin{n}"]
    V(NETS[f"pin{n}"], x, y + 0.05)
# ---- processor escapes pinned to the four free via sites between balls R4-V5 (top stub ball -> via): LCD_HSYNC (R5),
# SYSBOOT6 (T3, leaving from the ball's east side, > 0.5 mm from DDR_A10) and LCD_VSYNC (U5); SYSBOOT10 has its ball via ----
# LCD_HSYNC takes the free site between R4/R5/T4/T5 (inner3 exit to the north-east); SYSBOOT6 and SYSBOOT10 leave
# through the pocket south of T3/U3 (top channel and inner3 channel, opened by C_HS_CPU_T18's via moved in its land)
for net, a, b in (("LCD_HSYNC", [(1.8, -6.25)], (1.4, -6.65)),):
    T(net, "top", a + [b]); V(net, *b)
# ---- C_HS_CPU_T18 at its new place: via-in-pad to the planes, as before ----
V("GND", -0.2201, -9.75); V("VDDS_DDR", 0.6201, -9.75)
# ---- the V-row balls' vias in ball order (west to east) in the free row south of the bypass capacitors: the routes
# ball -> via and via -> transmitter cannot cross ----
VROW = {"LCD_PCLK": (1.0, -10.65), "HDMI_I2C_SDA": (1.6, -10.65), "HDMI_RST_N": (2.2, -10.65), "HDMI_I2C_SCL": (2.8, -10.65)}
# (no longer pinned: the router places these escapes itself; the CPU keeps driving PCLK, I2C and the reset)
# ---- unused inputs and the address strap tied into the exposed pad ----
for n in list(range(2, 8)) + [32, 41, 42, 43, 50, 52, 59, 60, 61]:
    (x, y), (sx, sy) = inner_end(f"pin{n}")
    T("GND", "bottom", [(x, y), (x + sx * 0.6, y + sy * 0.6)], 0.15)


def fixed_objs():
    out = []
    for f in FIXED:
        if f["kind"] == "trace":
            out.append(dict(geom=LineString(f["pts"]).buffer(f["w"] / 2, 8), net=f["net"], layers=[f["layer"]], kind="trace", ref="fixed", ddr=False, new=True))
        else:
            out.append(dict(geom=Point(f["x"], f["y"]).buffer(0.15, 16), net=f["net"], layers=list(LAY), kind="via", ref=f.get("ref", "fixed"), ddr=False, new=True, xy=(f["x"], f["y"])))
    return out


def tasks():
    land = lambda ref: ("land", ref)
    t = []
    # LCD data from the strap nets (ball via / strap resistor copper) to the transmitter
    for n in list(range(36, 41)) + list(range(44, 50)) + [53, 54, 55, 57, 58]:
        t.append((NETS[f"pin{n}"], 0.1, [land(f"U_HDMI.pin{n}")], "net"))
    for n, ball in ((51, "V5"), (62, "R6"), (63, "R5"), (64, "U5")):
        # HSYNC / VSYNC: their pinned escape is part of the net's copper, so the route joins the net
        if n == 51:
            t += [("LCD_PCLK", 0.1, [land("U_HDMI.pin51")], [land("U1.V5")])]
            continue
        t.append((NETS[f"pin{n}"], 0.1, [land(f"U_HDMI.pin{n}")], "net" if n in (63, 64) else [land(f"U1.{ball}")]))
    # V-row nets: ball -> its pinned via, transmitter pin -> that via, pull resistor -> net
    for net, pin, res in (("HDMI_RST_N", 33, "R_HDMI_RST_PD"), ("HDMI_I2C_SDA", 11, "R_HDMI_I2C_SDA_PU"), ("HDMI_I2C_SCL", 12, "R_HDMI_I2C_SCL_PU")):
        t += [(net, 0.1, [land(f"U_HDMI.pin{pin}")], [land("U1." + BALL[net])]), (net, 0.1, [land(f"{res}.pin1")], "net")]
    for net, pin, j2 in (("HDMI0_SCL", 16, "pin100"), ("HDMI0_SDA", 15, "pin99"), ("HDMI0_HOTPLUG", 14, "pin53"), ("HDMI0_CEC", 17, "pin51")):
        t.append((net, 0.1, [land(f"J2.{j2}")], [land(f"U_HDMI.pin{pin}")]))
    for d, r in (("D_HDMI_SCL", "R_HDMI_SCL_PU"), ("D_HDMI_SDA", "R_HDMI_SDA_PU"), ("D_HDMI_HPD", "R_HDMI_HPD_PD"), ("D_HDMI_CEC", "R_HDMI_CEC_PU")):
        net = PARTS[d][6]["pin1"]
        t.append((net, 0.1, [land(f"{d}.pin1")], "net")); t.append((net, 0.1, [land(f"{r}.pin1")], "net"))
    t.append(("HDMI_REXT", 0.1, [land("U_HDMI.pin20")], [land("R_HDMI_REXT.pin1")]))
    # supplies: each land to the net's copper (pours, vias, earlier routes)
    t.append(("HDMI_1V2", 0.2, [land("U_HDMI_1V2.pin5")], [land("C_HDMI_1V2_OUT.pin1")]))
    for ref in ("C_HDMI_P8.pin1", "U_HDMI.pin8", "C_HDMI_P18.pin1", "U_HDMI.pin18", "C_HDMI_P23.pin1", "U_HDMI.pin23", "C_HDMI_P28.pin1", "U_HDMI.pin28",
                "C_HDMI_P35.pin1", "U_HDMI.pin35"):
        t.append(("HDMI_1V2", 0.2, [land(ref)], "net"))
    for ref in ("U_HDMI_1V2.pin1", "U_HDMI_1V2.pin3", "C_HDMI_1V2_IN.pin1", "C_HDMI_P13.pin1", "U_HDMI.pin13", "C_HDMI_P19.pin1", "U_HDMI.pin19", "R_HDMI_CEC_PU.pin2"):
        # AVDD33 / DVDD33 lands draw tens of mA: 0.15 mm fits between the west lands and the exposed pad
        t.append(("VDD_3V3", 0.15 if ref.startswith("U_HDMI.") else 0.2, [land(ref)], "net"))
    for ref in ("C_HDMI_P1.pin1", "U_HDMI.pin1", "C_HDMI_P34.pin1", "U_HDMI.pin34", "R_HDMI_I2C_SDA_PU.pin2", "R_HDMI_I2C_SCL_PU.pin2"):
        t.append(("GPIO_IO", 0.2, [land(ref)], "net"))
    for ref in ("R_HDMI_SCL_PU.pin2", "R_HDMI_SDA_PU.pin2"):
        t.append(("VIN_5V", 0.2, [land(ref)], "net"))
    for name, (_, _, _, _, _, _, nets) in PARTS.items():
        for pin, net in nets.items():
            if net == "GND" and name != "U_HDMI":
                t.append(("GND", 0.2, [land(f"{name}.{pin}")], "net"))
    base_nets = {"C_HS_CPU_T18": None, "R_SYSBOOT2": ("SYSBOOT2", "GPIO_IO"), "R_SYSBOOT6": ("SYSBOOT6", "GND"), "R_SYSBOOT7": ("SYSBOOT7", "GND"), "R_SYSBOOT10": ("SYSBOOT10", "GND"),
                 "R_SYSBOOT13": ("SYSBOOT13", "GND"), "R_SYSBOOT14": ("SYSBOOT14", "GPIO_IO"), "R_SYSBOOT15": ("SYSBOOT15", "GND"),
                 "R_SYSBOOT12": ("SYSBOOT12", "GND"), "R_SYSBOOT3": ("SYSBOOT3", "GND"), "R_SYSBOOT11": ("SYSBOOT11", "GND")}
    base_nets["U_CM4_PG1"] = {"pin1": ("RUN_PG", 0.1), "pin2": ("GND", 0.2), "pin3": ("VDDS_RTC", 0.1), "pin5": ("CM4_1V8", 0.1), "pin6": ("VDDS_RTC", 0.1)}
    base_nets["C_CM4_PG1"] = ("VDDS_RTC", "GND")
    for name in MOVED:
        if base_nets.get(name) is None: continue
        if isinstance(base_nets[name], dict):
            for pin, (n, w) in base_nets[name].items(): t.append((n, w, [land(f"{name}.{pin}")], "net"))
            continue
        n1, n2 = base_nets[name]
        t.append((n1, 0.1, [land(f"{name}.pin1")], "net")); t.append((n2, 0.2, [land(f"{name}.pin2")], "net"))
    return t
