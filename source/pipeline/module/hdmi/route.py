# Stage 2: hand-placed copper at the transmitter (TMDS stubs and vias, escapes, ground ties, bypass stubs), then the
# remaining connections routed on the 0.05 mm grid (grid.py) against the frozen board. Output: hdmi/copper.json
# (board coordinates) for stage 3 (apply.py).
import json, math, os, sys, time
import numpy as np
from shapely.geometry import Point, LineString, box
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from design import edited, check_lands, LAY
from parts import PARTS, CX, CY, pads_of
import grid as GR

HERE = os.path.dirname(os.path.abspath(__file__))
L = {n: k for k, n in enumerate(LAY)}
FIXED = []  # dict(kind='trace'|'via', net, layer, pts, w) / (x, y)


def T(net, layer, pts, w=0.1):
    FIXED.append(dict(kind="trace", net=net, layer=layer, pts=[tuple(map(lambda v: round(v, 4), p)) for p in pts], w=w))


def V(net, x, y):
    FIXED.append(dict(kind="via", net=net, x=round(x, 4), y=round(y, 4)))


def pinx(n):  # south row pin n x
    return CX - 3.75 + 0.5 * (n - 17)


NETS = PARTS["U_HDMI"][6]
# ---- TMDS: inward stub to a via under the body, bottom diagonal in the J2 gap to the pad tip ----
J2X = {"HDMI0_CLK_N": -10.3, "HDMI0_CLK_P": -9.9, "HDMI0_TX0_N": -9.1, "HDMI0_TX0_P": -8.7, "HDMI0_TX1_N": -7.9,
       "HDMI0_TX1_P": -7.5, "HDMI0_TX2_N": -6.7, "HDMI0_TX2_P": -6.3}
SY = CY - 3.95  # south land inner end
VY = -17.15
for n in (21, 22, 24, 25, 26, 27, 29, 30):
    net = NETS[f"pin{n}"]; x = pinx(n)
    T(net, "top", [(x, SY + 0.05), (x, VY)]); V(net, x, VY)
    T(net, "bottom", [(x, VY), (J2X[net], -17.8), (J2X[net], -18.05)])
# south supply pins 19, 23, 28 and CEC 17: inward stub + via (joined on the inner/bottom layers by the router)
for n in (19, 23, 28):
    net = NETS[f"pin{n}"]; x = pinx(n)
    T(net, "top", [(x, SY + 0.05), (x, VY)], 0.1); V(net, x, VY)
T("HDMI0_CEC", "top", [(pinx(17), SY + 0.05), (pinx(17) + 0.1, -16.95)], 0.1); V("HDMI0_CEC", pinx(17) + 0.1, -16.95)
# pin 18 (PVCC12) to its 0201 below the body; pin 20 (REXT) to its resistor; both returns to J2 pin 98's ground via
T("HDMI_1V2", "top", [(pinx(18), CY - 4.65), (-12.4, -18.9)], 0.15)
T("HDMI_REXT", "top", [(pinx(20), CY - 4.65), (-11.25, -18.9)], 0.1)
T("GND", "top", [(-12.4, -19.42), (-11.9, -19.42), (-11.25, -19.42)], 0.15)
T("GND", "top", [(-11.9, -19.42), (-11.9, -18.55)], 0.15)
# PCADR (pin 32) to J2 pin 62's ground via; ENTEST resistor's ground side to the same via
T("GND", "top", [(pinx(32), CY - 4.65), (-4.7, -18.55)], 0.1)
T("GND", "top", [(-4.36, -19.25), (-4.7, -18.55)], 0.1)
# ---- north row: every pin escapes inward to a via 0.25 mm inside its land ----
NY0 = CY + 3.95
NORTH_VIA = {}
def north_vias(D):
    """via in the land (filled, capped vias as on the rest of the board) where it keeps 0.5 mm from all DDR copper on
    every layer; the other north pins are left to the router from their lands"""
    ddr = [o['geom'] for o in D['objs'] if o['ddr']]
    for n in range(49, 65):
        net = NETS[f"pin{n}"]; x = CX + 3.75 - 0.5 * (n - 49)
        g = Point(x, CY + 4.325).buffer(0.15, 16)
        if min(g.distance(d) for d in ddr) >= 0.5 + 0.012:
            V(net, x, CY + 4.325); NORTH_VIA[n] = True
# ---- west: ground ties of pins 2-7 into the exposed pad; bypass caps of pins 1, 8, 9, 13 ----
WX = CX - 3.95
for n in range(2, 8):
    y = CY + 3.75 - 0.5 * (n - 1)
    T("GND", "top", [(WX + 0.05, y), (WX + 0.2, y)], 0.15)
T("GND", "top", [(WX + 0.2, CY + 3.25), (WX + 0.2, -13.0), (-10.75, -13.0)], 0.15)
for n, cap in ((1, "C_HDMI_P1"), (8, "C_HDMI_P8"), (9, "C_HDMI_P9"), (13, "C_HDMI_P13")):
    y = CY + 3.75 - 0.5 * (n - 1)
    T(NETS[f"pin{n}"], "top", [(CX - 4.65, y), (-14.0, y)], 0.15)
    if n in (1, 13):
        T("GND", "top", [(-14.57, y), (-15.0, y)], 0.15); V("GND", -15.0, y)
# pins 8/9 bypass returns: to pin 7 (ground) at the west land row; the bottom below them carries VIN_5V
T("GND", "top", [(-14.57, -13.80), (-14.57, -12.80), (CX - 4.65, -12.80)], 0.15)
# ---- east: ground ties of pins 41-43 ----
EX = CX + 3.95
for n in (41, 42, 43):
    y = CY - 3.75 + 0.5 * (n - 33)
    T("GND", "top", [(EX - 0.05, y), (EX - 0.3, y)], 0.15)
T("GND", "top", [(EX - 0.3, CY - 3.75 + 4.0), (EX - 0.3, CY - 3.75 + 5.0)], 0.15)
V("GND", EX - 0.6, CY - 3.75 + 4.5)
T("GND", "top", [(EX - 0.3, CY - 3.75 + 4.5), (EX - 0.6, CY - 3.75 + 4.5)], 0.15)
# ---- exposed pad: 12 ground vias clear of the bottom VIN_5V copper and J2's pads ----
for x in (-10.4, -9.5, -8.6, -7.7):
    for y in (-13.65, -14.3, -14.95):
        V("GND", x, y)
# ---- J2 pin 61 (ground) joined on the bottom to pin 55's ground pad and via (its own via had to go) ----
T("GND", "bottom", [(-4.7, -15.9), (-4.7, -16.15), (-3.5, -16.15), (-3.5, -15.9)], 0.1)


def fixed_objs():
    out = []
    if not NORTH_VIA:
        north_vias(edited_cache())
    for f in FIXED:
        if f["kind"] == "trace":
            g = LineString(f["pts"]).buffer(f["w"] / 2, 8)
            out.append(dict(geom=g, net=f["net"], layers=[f["layer"]], kind="trace", ref="fixed", ddr=False, new=True))
        else:
            out.append(dict(geom=Point(f["x"], f["y"]).buffer(0.15, 16), net=f["net"], layers=list(LAY), kind="via", ref="fixed", ddr=False, new=True, xy=(f["x"], f["y"])))
    return out


_D = {}
def edited_cache():
    if 'D' not in _D: _D['D'] = edited(CIRCUIT)
    return _D['D']
CIRCUIT = os.path.join(HERE, '../../../../index.circuit.json')

# ---- connections for the router: (net, width, start refs, goal: 'net' (existing copper of the net) or [refs]) ----
def tasks():
    t = []
    land = lambda ref: ("land", ref)
    # strap resistors back to their balls first (the escapes under the ball field), then the transmitter's pins
    for k in range(16):
        t.append((f"SYSBOOT{k}", 0.1, [land(f"R_SYSBOOT{k}.pin1"), land(f"R_SYSBOOT{k}.pin2")], "net"))
    for n in list(range(36, 41)) + list(range(44, 49)):
        t.append((NETS[f"pin{n}"], 0.1, [land(f"U_HDMI.pin{n}")], "net"))
    for n in (49, 53, 54, 55, 57, 58):
        t.append((NETS[f"pin{n}"], 0.1, [land(f"U_HDMI.pin{n}")], "net"))
    for n in (50, 52, 59, 60, 61):
        if n not in NORTH_VIA: t.append(("GND", 0.1, [land(f"U_HDMI.pin{n}")], "net"))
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
    t.append(("HDMI_ENTEST", 0.1, [land("U_HDMI.pin31")], [land("R_HDMI_ENTEST.pin1")]))
    # supplies
    for ref in ("U_HDMI_1V2.pin5", "C_HDMI_1V2_OUT.pin1", "U_HDMI.pin8", "U_HDMI.pin18", "U_HDMI.pin23", "U_HDMI.pin28", "U_HDMI.pin35", "U_HDMI.pin56"):
        t.append(("HDMI_1V2", 0.2, [land(ref)], "net" if ref != "U_HDMI_1V2.pin5" else [land("C_HDMI_1V2_OUT.pin1")]))
    t = [x for x in t if not (x[0] == "HDMI_1V2" and x[2][0][1] == "C_HDMI_1V2_OUT.pin1")]
    for ref in ("U_HDMI_1V2.pin1", "U_HDMI_1V2.pin3", "C_HDMI_1V2_IN.pin1", "U_HDMI.pin9", "U_HDMI.pin13", "U_HDMI.pin19", "R_HDMI_CEC_PU.pin2"):
        t.append(("VDD_3V3", 0.2, [land(ref)], "net"))
    for ref in ("U_HDMI.pin1", "U_HDMI.pin34", "R_HDMI_I2C_SDA_PU.pin2", "R_HDMI_I2C_SCL_PU.pin2", "R_HDMI_INT_PU.pin2"):
        t.append(("GPIO_IO", 0.2, [land(ref)], "net"))
    for ref in ("R_HDMI_SCL_PU.pin2", "R_HDMI_SDA_PU.pin2"):
        t.append(("VIN_5V", 0.2, [land(ref)], "net"))
    # moved parts
    for ref, net in (("U_GPIO_1V8.pin1", "GPIO_1V8"), ("C_GPIO_LDO_OUT.pin1", "GPIO_1V8"), ("U_GPIO_1V8.pin4", "VDD_3V3"), ("U_GPIO_1V8.pin6", "VDD_3V3"),
                     ("C_GPIO_LDO_IN.pin1", "VDD_3V3"), ("U_CM4_PG1.pin1", "RUN_PG"), ("U_CM4_PG1.pin3", "VDDS_RTC"), ("U_CM4_PG1.pin6", "VDDS_RTC"),
                     ("C_CM4_PG1.pin1", "VDDS_RTC"), ("U_CM4_PG1.pin5", "CM4_1V8"), ("C_BANK2_BULK.pin1", "PMIC_LDO2")):
        t.append((net, 0.2 if net not in ("RUN_PG",) else 0.1, [land(ref)], "net"))
    # every ground land: to a ground plane (inner1/inner4) through its own via or other ground copper
    gl = []
    for name, (_, _, _, _, _, _, nets) in PARTS.items():
        for pin, net in nets.items():
            if net == "GND" and not (name == "U_HDMI"): gl.append(f"{name}.{pin}")
    gl += ["U_GPIO_1V8.pin3", "U_GPIO_1V8.pin7", "C_GPIO_LDO_OUT.pin2", "C_GPIO_LDO_IN.pin2", "U_CM4_PG1.pin2", "C_CM4_PG1.pin2", "C_BANK2_BULK.pin2"]
    for ref in gl:
        t.append(("GND", 0.2, [land(ref)], "net"))
    return t


def run(circuit_path, only=None, seed_order=None):
    global CIRCUIT
    CIRCUIT = circuit_path
    D = edited_cache()
    fobjs = fixed_objs()
    bad = check_lands(D, fobjs)
    if bad:
        print("fixed copper conflicts:"); [print("  ", b) for b in bad[:40]]
    W = (-24.6, -19.9, 6.6, -3.6)
    G = GR.Grid(W[0], W[1], W[2], W[3], D["holes"], (-27.5, -20.0, 27.5, 20.0))
    win = box(W[0] - 1, W[1] - 1, W[2] + 1, W[3] + 1)
    lands = {o["ref"]: o for o in D["lands"]}
    for o in D["objs"]:
        if not o["geom"].intersects(win): continue
        # every non-DDR pour may be cut by new copper (antipads, crossings); cut pours are repaired afterwards
        carve = o["kind"] == "pour" and not o["ddr"]
        G.add(o["geom"], o["net"], [L[x] for x in o["layers"]], ddr=o["ddr"], pour=o["kind"] == "pour", carve=carve, kind=o["kind"])
    for o in D["lands"] + fobjs:
        G.add(o["geom"], o["net"], [L[x] for x in o["layers"]], kind=o["kind"])
    t0 = time.time(); G.build(widths=(0.1, 0.15, 0.2)); print(f"grid {G.nx}x{G.ny} stamped in {time.time()-t0:.0f}s, {len(G.objs)} objects")
    # USB/SD/oscillator protected windows: no new drill within the window capsule + 0.275 mm
    sec = json.load(open(os.path.join(os.path.dirname(HERE), "frozen-inputs/protected-secondary.json")))
    for w in sec["windows"]:
        a, b = (w["a"]["x"] + 50.2, w["a"]["y"] - 17.0), (w["b"]["x"] + 50.2, w["b"]["y"] - 17.0)
        g = LineString([a, b]) if a != b else Point(a)
        r = w["radius"] / math.cos(math.pi / 16) + 0.275
        c = G._cells(g, r)
        if c: j0, i0, m = c; G.vb[j0:j0 + m.shape[0], i0:i0 + m.shape[1]][m] += 1000
    routed = []
    fails = []
    tl = tasks()
    if only: tl = [x for x in tl if x[0] in only]
    for (net, w, starts, goal) in tl:
        wk = min(G.widths, key=lambda v: abs(v - w))
        def cells(refs):
            st = []
            for kind, ref in refs:
                o = lands.get(ref)
                if o is None:  # an existing land (U1 ball, J2 pad, R_SYSBOOT)
                    o = next((q for q in D["objs"] if q["kind"] == "pad" and q["ref"] == ref), None)
                c = G._cells(o["geom"].buffer(-0.02) if o["geom"].area > 0.01 else o["geom"], 0.0)
                j0, i0, m = c
                for (j, i) in np.argwhere(m):
                    for l in o["layers"]:
                        st.append((L[l], j0 + j, i0 + i))
            return st
        st = cells(starts)
        if goal == "net":
            # the net's copper not joined to the start land: everything of the net minus the start land's own fixed copper
            gm = np.zeros((len(LAY), G.ny, G.nx), bool); gv = np.zeros((G.ny, G.nx), bool)
            startg = [lands.get(r) or next(q for q in D["objs"] if q["kind"] == "pad" and q["ref"] == r) for _, r in starts]
            from comps import components
            cs = components([o for o in G.objs if o["net"] == net], net)
            sg = [s["geom"] for s in startg]
            attached = [o for c in cs if any(o["geom"].distance(g) < 1e-3 for o in c for g in sg) for o in c]
            # goal: the net's main copper (its largest piece by copper area); a start already on it is joined
            main = max(cs, key=lambda c: sum(o["geom"].area for o in c))
            if any(id(o) in set(map(id, attached)) for o in main):
                print(f"  {net}: {starts[0][1]} already joined"); continue
            ids = set(id(o) for c in cs if c is not main for o in c)
            for o in G.objs:
                if o["net"] != net or id(o) in ids: continue
                c = G._cells(o["geom"], 0.0)
                if c is None: continue
                j0, i0, m = c
                for l in o["layers"]:
                    if l in GR.SIG: gm[l, j0:j0 + m.shape[0], i0:i0 + m.shape[1]] |= m
                if o["kind"] == "pour":
                    ci = G._cells(o["geom"].buffer(-0.03), 0.0)
                    if ci: jj, ii, mm = ci; gv[jj:jj + mm.shape[0], ii:ii + mm.shape[1]] |= mm
                else:
                    gv[j0:j0 + m.shape[0], i0:i0 + m.shape[1]] |= m
            # start cells already inside the goal: connected
            if any(gm[l, j, i] for l, j, i in st):
                print(f"  {net}: {starts[0][1]} already joined"); continue
        else:
            gm = np.zeros((len(LAY), G.ny, G.nx), bool); gv = np.zeros((G.ny, G.nx), bool)
            for l, j, i in cells(goal): gm[l, j, i] = True
        t1 = time.time()
        if os.environ.get('DBG') and starts[0][1] == os.environ['DBG']:
            print('DBG comps', len(cs) if goal == 'net' else '-', 'attached', len(attached) if goal == 'net' else '-', 'gv', gv.sum(), 'gm', gm.sum(), 'gv@start', sum(gv[j, i] for _, j, i in st), 'vb@start', [G.own_mask(net, wk)[1][j, i] for _, j, i in st[:3]])
        path = GR.astar(G, net, wk, st, gm, gv)
        if path is None:
            print(f"FAIL {net} {starts} -> {goal if goal=='net' else goal}"); fails.append((net, starts)); continue
        runs, vias = GR.path_to_copper(G, path, wk)
        for l, pts in runs:
            if len(pts) >= 2:
                g = LineString(pts).buffer(wk / 2, 8)
                G.add_live(g, net, [l], kind="trace"); routed.append(dict(kind="trace", net=net, layer=LAY[l], pts=[(round(x, 4), round(y, 4)) for x, y in pts], w=wk))
        for (x, y) in vias:
            G.add_live(Point(x, y).buffer(0.15, 16), net, list(range(6)), kind="via"); routed.append(dict(kind="via", net=net, x=round(x, 4), y=round(y, 4)))
        ln = sum(LineString(p).length for l, p in runs if len(p) >= 2)
        print(f"  {net:14s} {starts[0][1]:22s} {ln:6.2f} mm {len(vias)} vias  {time.time()-t1:.1f}s")
    json.dump(dict(fixed=FIXED, routed=routed, fails=[f[0] for f in fails]), open(HERE + "/copper.json", "w"), indent=0)
    print(f"{len(fails)} failed")
    return G, D, routed, fails


if __name__ == "__main__":
    run(sys.argv[1], only=set(sys.argv[2].split(",")) if len(sys.argv) > 2 else None)
