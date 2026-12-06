# Stage 2 inputs: hand-placed copper at the transmitter (TMDS stubs from J2's pads straight into the MS7210's north
# lands on the bottom side, exposed-pad ground vias, ground ties of the unused inputs) and the connection list for
# the negotiated router (negotiate.py). Board coordinates.
import os, sys
from shapely.geometry import Point, LineString
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from design import edited, LAY
from parts import PARTS, CX, CY, pads_of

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
            out.append(dict(geom=Point(f["x"], f["y"]).buffer(0.15, 16), net=f["net"], layers=list(LAY), kind="via", ref="fixed", ddr=False, new=True, xy=(f["x"], f["y"])))
    return out


def tasks():
    land = lambda ref: ("land", ref)
    t = []
    # LCD data from the strap nets (ball via / strap resistor copper) to the transmitter
    for n in list(range(36, 41)) + list(range(44, 50)) + [53, 54, 55, 57, 58]:
        t.append((NETS[f"pin{n}"], 0.1, [land(f"U_HDMI.pin{n}")], "net"))
    for n, ball in ((51, "V5"), (62, "R6"), (63, "R5"), (64, "U5")):
        t.append((NETS[f"pin{n}"], 0.1, [land(f"U_HDMI.pin{n}")], [land(f"U1.{ball}")]))
    t += [("HDMI_RST_N", 0.1, [land("U_HDMI.pin33")], [land("U1.V6")]), ("HDMI_RST_N", 0.1, [land("R_HDMI_RST_PD.pin1")], "net"),
          ("HDMI_I2C_SDA", 0.1, [land("U_HDMI.pin11")], [land("U1.V7")]), ("HDMI_I2C_SDA", 0.1, [land("R_HDMI_I2C_SDA_PU.pin1")], "net"),
          ("HDMI_I2C_SCL", 0.1, [land("U_HDMI.pin12")], [land("U1.V8")]), ("HDMI_I2C_SCL", 0.1, [land("R_HDMI_I2C_SCL_PU.pin1")], "net"),
          ("HDMI_INT_N", 0.1, [land("U_HDMI.pin10")], [land("U1.V9")]), ("HDMI_INT_N", 0.1, [land("R_HDMI_INT_PU.pin1")], "net")]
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
        t.append(("VDD_3V3", 0.2, [land(ref)], "net"))
    for ref in ("C_HDMI_P1.pin1", "U_HDMI.pin1", "C_HDMI_P34.pin1", "U_HDMI.pin34", "R_HDMI_I2C_SDA_PU.pin2", "R_HDMI_I2C_SCL_PU.pin2", "R_HDMI_INT_PU.pin2"):
        t.append(("GPIO_IO", 0.2, [land(ref)], "net"))
    for ref in ("R_HDMI_SCL_PU.pin2", "R_HDMI_SDA_PU.pin2"):
        t.append(("VIN_5V", 0.2, [land(ref)], "net"))
    for name, (_, _, _, _, _, _, nets) in PARTS.items():
        for pin, net in nets.items():
            if net == "GND" and name != "U_HDMI":
                t.append(("GND", 0.2, [land(f"{name}.{pin}")], "net"))
    return t
