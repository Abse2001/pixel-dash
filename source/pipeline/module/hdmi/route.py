# Stage 2 inputs: hand-placed copper at the transmitter (exposed-pad ground vias, ground ties of the unused inputs,
# the processor-side HSYNC escape) and the connection list for the negotiated router (negotiate.py), which also
# routes the TMDS pairs from the transmitter's east lands to J2's south-row HDMI pads. Board coordinates.
# The MS7210 is on the top side in the south-west corner, inside the CM4 outline.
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
HP = pads_of("MS7210", CX, CY, 0, "top")  # pin -> (x, y, w, h)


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


# ---- filled vias in the supply lands (the board's filled/capped via-in-pad process): each supply pin drops straight
# to its bypass capacitor on the bottom and to the inner layers, instead of competing for the corridor ----
SUPPLY_PINS = (1, 8, 13, 18, 19, 23, 28, 34, 35)
for n in SUPPLY_PINS:
    x, y, w, h = HP[f"pin{n}"]
    V(NETS[f"pin{n}"], x, y)
# ---- filled vias in the used signal lands of the north (red/green data, reset) and west (PCLK, blue data, syncs)
# rows and the I2C pins: the north lands face the DDR keep-out and the west lands the mounting hole, so their lines
# drop to an inner layer under the package and leave east toward the processor ----
SIGNAL_VIA_PINS = (11, 12, 33, 36, 37, 38, 39, 40, 44, 45, 46, 47, 48, 49, 51, 53, 54, 55, 57, 58, 62, 63, 64)
# Pins 36-39 sit over the inner3 DDR_VREF strip (frozen DDR copper; check-ddr-measured rule 3: a new via keeps
# >= 0.3 mm from DDR copper on every layer, a new trace >= 0.5 mm on its layer). Their vias move off the strip:
# 36 to its land's north end, 37 a 0.25 mm dogbone, 38 along y -8.9 to the west side of the strip, 39 to its
# land's inner end. Positions found by a search against the edited board (all >= 0.31 mm from DDR copper).
VREF_ESCAPE = {
    36: [(-15.05, -9.2)],
    37: [(-15.5499, -9.2), (-15.4, -9.0)],
    38: [(-16.0501, -9.2), (-16.0501, -8.9), (-17.7, -8.9)],
    39: [(-16.5499, -9.75)],
}
for n in SIGNAL_VIA_PINS:
    x, y, w, h = HP[f"pin{n}"]
    if n in VREF_ESCAPE:
        pts = VREF_ESCAPE[n]
        T(NETS[f"pin{n}"], "top", [(x, y)] + pts)
        V(NETS[f"pin{n}"], *pts[-1])
        continue
    V(NETS[f"pin{n}"], x, y)
# ---- exposed pad: ground vias wherever they clear the bottom-side lands and the fixed vias ----
def _epad_vias():
    from shapely.geometry import Point as _P
    D = edited_cache()
    others = [l["geom"] for l in D["lands"] if l["layers"] == ["bottom"] and l["net"] != "GND"]
    others += [_P(f["x"], f["y"]).buffer(0.15) for f in FIXED if f["kind"] == "via" and f["net"] != "GND"]
    out = []
    for i in range(9):
        for j in range(9):
            x, y = CX - 3.2 + 0.8 * i, CY - 3.2 + 0.8 * j
            p = _P(x, y)
            if all(g.distance(p) >= 0.15 + 0.2 for g in others) and all(p.distance(_P(a, b)) >= 0.7 for a, b in out): out.append((x, y))
    return out
for x, y in _epad_vias()[:16]:
    V("GND", x, y)
# ---- processor escapes pinned to the four free via sites between balls R4-V5 (top stub ball -> via): LCD_HSYNC (R5),
# SYSBOOT6 (T3, leaving from the ball's east side, > 0.5 mm from DDR_A10) and LCD_VSYNC (U5); SYSBOOT10 has its ball via ----
# LCD_HSYNC takes the free site between R4/R5/T4/T5 (inner3 exit to the north-east); SYSBOOT6 and SYSBOOT10 leave
# through the pocket south of T3/U3 (top channel and inner3 channel, opened by C_HS_CPU_T18's via moved in its land)
for net, a, b in (("LCD_HSYNC", [(1.8, -6.25)], (1.4, -6.65)),):
    T(net, "top", a + [b]); V(net, *b)
# ---- processor pocket escapes (hand-placed: exact-geometry grid search at 0.025 mm, then straightened where the
# straight segment keeps every clearance): the ball
# vias of SYSBOOT6/7/10 and balls U5 (VSYNC), V5 (PCLK), V6-V8 (transmitter I2C and reset) leave the BGA's south-west
# corner on separate layers to a via row south
# of it. Traces start inside their land on the side away from DDR_A10 (new copper keeps >= 0.5 mm, check-ddr-measured
# rule 3); exit vias keep >= 0.55 mm from DDR/oscillator copper (the router's own via margin) and >= 0.65 mm from
# each other (a line passes between two); the negotiated
# router held the pocket one channel short. ----
import os as _os_r
POCKET = {"LCD_PCLK": {"segs": [["top", [[1.8, -8.75], [1.8, -10.45]]]], "exit": [1.8, -10.45], "vias": []}, "LCD_VSYNC": {"segs": [["top", [[1.8, -7.75], [1.675, -7.625]]], ["inner1", [[1.675, -7.625], [1.2, -8.1], [1.175, -8.15], [1.175, -8.4], [1.275, -8.5], [1.3, -8.55], [1.3, -8.8], [1.2, -8.9], [0.875, -10.375]]]], "exit": [0.875, -10.375], "vias": [[1.675, -7.625]]}, "HDMI_I2C_SCL": {"segs": [["top", [[3.4, -8.75], [3.4, -10.05], [2.975, -10.475]]]], "exit": [2.975, -10.475], "vias": []}, "SYSBOOT10": {"segs": [["inner1", [[0.3, -7.85], [0.475, -8.175], [0.5, -8.55], [0.5, -9.425], [0.325, -9.625], [0.225, -10.35]]]], "exit": [0.225, -10.35], "vias": []}, "HDMI_RST_N": {"segs": [["top", [[4.2, -8.75], [4.425, -9.675]]], ["inner1", [[4.425, -9.675], [3.975, -10.125], [2.875, -11.125]]]], "exit": [2.875, -11.125], "vias": [[4.425, -9.675]]}, "HDMI_I2C_SDA": {"segs": [["top", [[2.6, -8.75], [2.625, -8.95], [2.625, -10.55], [2.25, -10.925]]]], "exit": [2.25, -10.925], "vias": []}, "SYSBOOT6": {"segs": [["inner4", [[0.2, -7.15], [0.5, -7.75], [0.5, -9.425], [-0.025, -10.0], [-0.425, -10.375]]]], "exit": [-0.425, -10.375], "vias": []}, "SYSBOOT7": {"segs": [["inner3", [[1.0, -7.15], [0.7, -7.75], [0.7, -9.4], [0.9, -9.6], [1.175, -10.275], [1.3, -10.875]]]], "exit": [1.3, -10.875], "vias": []}}
for _n, _e in ([kv for kv in POCKET.items() if kv[0] not in _os_r.environ.get("POCKET_SKIP", "").split(",")] if not _os_r.environ.get("NO_POCKET") else []):
    for _l, _pts in _e["segs"]:
        T(_n, _l, [tuple(p) for p in _pts])
    for _v in _e.get("vias", []):
        V(_n, *_v)  # dogbone: the ball's top stub drops to an inner layer here
    V(_n, *_e["exit"])
_POCKET_ON = set() if _os_r.environ.get("NO_POCKET") else set(POCKET) - set(_os_r.environ.get("POCKET_SKIP", "").split(","))
# ---- C_HS_CPU_T18 at its new place: via-in-pad to the planes, as before ----
V("GND", -0.2201, -9.75); V("VDDS_DDR", 0.6201, -9.75)
# ---- the V-row balls' vias in ball order (west to east) in the free row south of the bypass capacitors: the routes
# ball -> via and via -> transmitter cannot cross ----
VROW = {"LCD_PCLK": (1.0, -10.65), "HDMI_I2C_SDA": (1.6, -10.65), "HDMI_RST_N": (2.2, -10.65), "HDMI_I2C_SCL": (2.8, -10.65)}
# (no longer pinned: the router places these escapes itself; the CPU keeps driving PCLK, I2C and the reset)
# ---- unused inputs and the address strap tied into the exposed pad ----
for n in list(range(2, 8)) + [32, 41, 42, 43, 50, 52, 59, 60, 61]:
    (x, y), (sx, sy) = inner_end(f"pin{n}")
    T("GND", "top", [(x, y), (x + sx * 0.6, y + sy * 0.6)], 0.15)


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
            # with its pinned pocket escape the ball's copper reaches a via row: join the net there
            t += [("LCD_PCLK", 0.1, [land("U_HDMI.pin51")], "net" if "LCD_PCLK" in _POCKET_ON else [land("U1.V5")])]
            continue
        t.append((NETS[f"pin{n}"], 0.1, [land(f"U_HDMI.pin{n}")], "net" if n in (63, 64) else [land(f"U1.{ball}")]))
    # V-row nets: ball -> its pinned via, transmitter pin -> that via, pull resistor -> net
    for net, pin, res in (("HDMI_RST_N", 33, "R_HDMI_RST_PD"), ("HDMI_I2C_SDA", 11, "R_HDMI_I2C_SDA_PU"), ("HDMI_I2C_SCL", 12, "R_HDMI_I2C_SCL_PU")):
        t += [(net, 0.1, [land(f"U_HDMI.pin{pin}")], "net" if net in _POCKET_ON else [land("U1." + BALL[net])]), (net, 0.1, [land(f"{res}.pin1")], "net")]
    for net, pin, j2 in (("HDMI0_SCL", 16, "pin100"), ("HDMI0_SDA", 15, "pin99"), ("HDMI0_HOTPLUG", 14, "pin53"), ("HDMI0_CEC", 17, "pin51")):
        t.append((net, 0.1, [land(f"J2.{j2}")], [land(f"U_HDMI.pin{pin}")]))
    for d, r in (("D_HDMI_SCL", "R_HDMI_SCL_PU"), ("D_HDMI_SDA", "R_HDMI_SDA_PU"), ("D_HDMI_HPD", "R_HDMI_HPD_PD"), ("D_HDMI_CEC", "R_HDMI_CEC_PU")):
        net = PARTS[d][6]["pin1"]
        t.append((net, 0.1, [land(f"{d}.pin1")], "net")); t.append((net, 0.1, [land(f"{r}.pin1")], "net"))
    J2_TMDS = {"HDMI0_CLK_N": "pin90", "HDMI0_CLK_P": "pin88", "HDMI0_TX0_N": "pin84", "HDMI0_TX0_P": "pin82",
               "HDMI0_TX1_N": "pin78", "HDMI0_TX1_P": "pin76", "HDMI0_TX2_N": "pin72", "HDMI0_TX2_P": "pin70"}
    for n in (21, 22, 24, 25, 26, 27, 29, 30):
        net = NETS[f"pin{n}"]
        t.append((net, 0.1, [land(f"U_HDMI.pin{n}")], [land(f"J2.{J2_TMDS[net]}")]))
    t.append(("HDMI_REXT", 0.1, [land("U_HDMI.pin20")], [land("R_HDMI_REXT.pin1")]))
    # supplies: each land to the net's copper (pours, vias, earlier routes)
    t.append(("HDMI_1V2", 0.2, [land("U_HDMI_1V2.pin1")], [land("C_HDMI_1V2_OUT.pin1")]))
    for ref in ("C_HDMI_P8.pin1", "U_HDMI.pin8", "C_HDMI_P18.pin1", "U_HDMI.pin18", "C_HDMI_P23.pin1", "U_HDMI.pin23", "C_HDMI_P28.pin1", "U_HDMI.pin28",
                "C_HDMI_P35.pin1", "U_HDMI.pin35"):
        t.append(("HDMI_1V2", 0.2, [land(ref)], "net"))
    for ref in ("U_HDMI_1V2.pin6", "U_HDMI_1V2.pin4", "C_HDMI_1V2_IN.pin1", "C_HDMI_P13.pin1", "U_HDMI.pin13", "C_HDMI_P19.pin1", "U_HDMI.pin19", "R_HDMI_CEC_PU.pin2"):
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
    base_nets = {"C_BANK2_BULK": ("PMIC_LDO2", "GND"), "C_HS_CPU_T18": None, "R_SYSBOOT2": ("SYSBOOT2", "GPIO_IO"), "R_SYSBOOT6": ("SYSBOOT6", "GND"),
                 "R_SYSBOOT7": ("SYSBOOT7", "GND"), "R_SYSBOOT10": ("SYSBOOT10", "GND"), "R_SYSBOOT13": ("SYSBOOT13", "GND"),
                 "R_SYSBOOT14": ("SYSBOOT14", "GPIO_IO"), "R_SYSBOOT15": ("SYSBOOT15", "GND"), "R_SYSBOOT12": ("SYSBOOT12", "GND"),
                 "R_SYSBOOT3": ("SYSBOOT3", "GND"), "R_SYSBOOT11": ("SYSBOOT11", "GND")}
    for name in MOVED:
        if base_nets.get(name) is None: continue
        if isinstance(base_nets[name], dict):
            for pin, (n, w) in base_nets[name].items(): t.append((n, w, [land(f"{name}.{pin}")], "net"))
            continue
        n1, n2 = base_nets[name]
        t.append((n1, 0.1, [land(f"{name}.pin1")], "net")); t.append((n2, 0.2, [land(f"{name}.pin2")], "net"))
    return t
