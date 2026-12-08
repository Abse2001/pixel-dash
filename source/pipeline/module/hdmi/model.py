import json, os
# Copper model of the published board (rendered circuit JSON, board coordinates) with the net of every pad, and the
# edits the HDMI addition makes before routing: parts moved out of the transmitter's place, their own vias/paths
# removed, four J2 ground vias moved within their own pads.
import gzip, json, math, os, re
from shapely.geometry import Point, LineString, Polygon, box
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.dirname(HERE)
CX, CY = -50.2, 17.0  # plan -> board: (x - CX, y - CY)
LAY = ["top", "inner1", "inner2", "inner3", "inner4", "bottom"]
DDR_PARTS = ('C_HS_', 'C_BULK_DDR', 'C_VREF', 'R_VREF', 'C_RETURN_DDR', 'R_ZQ', 'R_VTP', 'Y_OSC0', 'C_OSC0')
# DDR bypass capacitors (GND / VDDS_DDR lands): new copper keeps 0.2 mm (twice the 0.1 mm rule) from their lands; the
# DDR-net parts (VREF, ZQ, VTP) and the oscillator keep the 0.5 mm of DDR copper
BYPASS_PARTS = ('C_HS_', 'C_BULK_DDR', 'C_RETURN_DDR')
BYPASS_GAP = 0.2 + 0.012


BASE_COMMIT = "f6cdcc307ed9bca1f9130128ee178e07d87ce526"  # published am3354-ddr3-module 0.8.4


def base(name):
    """the published board's pipeline input (plan/routes/pours) from git, cached under hdmi/base/"""
    p = f"{HERE}/base/{name}.json.gz"
    if not os.path.exists(p):
        import subprocess
        raw = subprocess.run(["git", "show", f"{BASE_COMMIT}:source/pipeline/module/{name}.json"], cwd=HERE, capture_output=True, check=True).stdout
        os.makedirs(f"{HERE}/base", exist_ok=True); open(p, "wb").write(gzip.compress(raw))
    return json.loads(gzip.decompress(open(p, "rb").read()))


def b2p(x, y):
    return round(x + CX, 6), round(y + CY, 6)


def p2b(x, y):
    return x - CX, y - CY


def is_ddr(net):
    return bool(net) and net.startswith("DDR_")


def pad_nets(plan, routes):
    pn = {}
    for k, n in plan["ballNet"].items(): pn[k] = n
    for p in plan["parts"]:
        for pin, n in p["nets"].items(): pn[f"{p['name']}.{pin}"] = n
    for p in plan["pins"]:
        if p["role"] != "SIG": pn[f"{p['conn']}.{p['pin']}"] = p["role"]
    for n, r in routes["nets"].items(): pn[f"{r['conn']}.{r['pin']}"] = n
    pn.update(J2_HDMI); pn.update(U1_HDMI)
    return pn


# AM3354 balls taken by the transmitter: LCD controller sync/clock/enable (mode 0) and four GPMC balls in GPIO mode
U1_HDMI = {"U1.V5": "LCD_PCLK", "U1.R6": "LCD_DE", "U1.R5": "LCD_HSYNC", "U1.U5": "LCD_VSYNC",
           **{"U1." + b: n for b, n in __import__("parts").CTRL_BALLS.items()}}


# CM4 HDMI0 pins (datasheet table 6) on J2 (local pin = CM4 pin - 100)
J2_HDMI = {"J2.pin100": "HDMI0_SCL", "J2.pin99": "HDMI0_SDA", "J2.pin53": "HDMI0_HOTPLUG", "J2.pin51": "HDMI0_CEC",
           "J2.pin90": "HDMI0_CLK_N", "J2.pin88": "HDMI0_CLK_P", "J2.pin84": "HDMI0_TX0_N", "J2.pin82": "HDMI0_TX0_P",
           "J2.pin78": "HDMI0_TX1_N", "J2.pin76": "HDMI0_TX1_P", "J2.pin72": "HDMI0_TX2_N", "J2.pin70": "HDMI0_TX2_P"}


def rendered_pads(cj):
    """[(ref, pin label, layer, shapely geom, (x, y, w, h | r))] from the rendered board"""
    sc = {e["source_component_id"]: e["name"] for e in cj if e["type"] == "source_component"}
    pc = {c["pcb_component_id"]: sc[c["source_component_id"]] for c in cj if c["type"] == "pcb_component"}
    sp = {e["source_port_id"]: e for e in cj if e["type"] == "source_port"}
    pp = {e["pcb_port_id"]: e for e in cj if e["type"] == "pcb_port"}
    out = []
    for e in cj:
        if e["type"] != "pcb_smtpad": continue
        ref = pc.get(e.get("pcb_component_id"), "?")
        port = sp.get(pp[e["pcb_port_id"]]["source_port_id"]) if e.get("pcb_port_id") else {}
        hints = (port or {}).get("port_hints", []) or []
        if ref in ("U1", "U_DDR"):
            label = next((h for h in hints if re.fullmatch(r"[A-Z]{1,2}\d+", h)), port.get("name"))
        else:
            label = next((h for h in hints if re.fullmatch(r"pin\d+", h)), (port or {}).get("name"))
        if e["shape"] == "circle":
            g = Point(e["x"], e["y"]).buffer(e["radius"], 16)
        else:
            g = box(e["x"] - e["width"] / 2, e["y"] - e["height"] / 2, e["x"] + e["width"] / 2, e["y"] + e["height"] / 2)
        out.append((ref, label, e["layer"], g))
    return out


def load_board(circuit_path):
    cj = json.load(open(circuit_path))
    plan, routes = base("plan"), base("routes")
    pn = pad_nets(plan, routes)
    objs = []  # dict(geom, net, layers, kind, ref)
    for ref, label, layer, g in rendered_pads(cj):
        net = pn.get(f"{ref}.{label}")
        objs.append(dict(geom=g, net=net or f"NC:{ref}.{label}", layers=[layer], kind="pad", ref=f"{ref}.{label}",
                         ddr=is_ddr(net) or (ref.startswith(DDR_PARTS) and not ref.startswith(BYPASS_PARTS)),
                         gap=BYPASS_GAP if ref.startswith(BYPASS_PARTS) and not is_ddr(net) else None))
    for e in cj:
        t = e["type"]
        if t == "pcb_trace":
            r = e["route"]
            for a, b in zip(r, r[1:]):
                if a.get("route_type") == "wire" and b.get("route_type") == "wire" and a["layer"] == b["layer"]:
                    g = LineString([(a["x"], a["y"]), (b["x"], b["y"])]).buffer(a["width"] / 2, 8) if (a["x"], a["y"]) != (b["x"], b["y"]) else Point(a["x"], a["y"]).buffer(a["width"] / 2, 8)
                    objs.append(dict(geom=g, net=e.get("net_name"), layers=[a["layer"]], kind="trace", ref="", ddr=is_ddr(e.get("net_name"))))
        elif t == "pcb_via":
            objs.append(dict(geom=Point(e["x"], e["y"]).buffer(e["outer_diameter"] / 2, 16), net=e.get("net_name"), layers=list(LAY), kind="via",
                             ref="", ddr=is_ddr(e.get("net_name")), xy=(e["x"], e["y"])))
        elif t == "pcb_copper_pour":
            b = e["brep_shape"]
            g = Polygon([(p["x"], p["y"]) for p in b["outer_ring"]["vertices"]], [[(p["x"], p["y"]) for p in h["vertices"]] for h in b.get("inner_rings") or []]).buffer(0)
            objs.append(dict(geom=g, net=e.get("net_name"), layers=[e["layer"]], kind="pour", ref="", ddr=is_ddr(e.get("net_name"))))
    holes = [(e["x"], e["y"], e["hole_diameter"] / 2) for e in cj if e["type"] == "pcb_hole"]
    return cj, plan, routes, pn, objs, holes


# pours new copper may cut back (router, apply.py and verify.py share this rule): planes and wide rails (>= 15 mm2) and
# the GPIO_IO / VDD_1V8 power islands under the processor; DDR pours and narrow signal strips are never cut
CARVE_NETS = {"GPIO_IO", "VDD_1V8"}


# pours that are connections (cutting them would split their net): hdmi/nocarve.json lists [net, layer, x, y] (a point
# inside the pour, board coordinates); the router keeps out of them like any other copper
try:
    NOCARVE = [tuple(r) for r in json.load(open(os.environ.get("NOCARVE_FILE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "nocarve.json")))]
except FileNotFoundError:
    NOCARVE = []


def carvable_pour(net, area, ddr=False, geom=None, layer=None):
    # non-DDR pours may be cut back, except the connection strips of NOCARVE; verify.py / check.ts prove each net is
    # one piece
    if ddr or (net or "").startswith("DDR_"): return False
    if geom is not None:
        from shapely.geometry import Point
        for n, l, x, y in NOCARVE:
            if n == net and l == layer and geom.contains(Point(x, y)): return False
    return True


# reference copper within 0.4 mm (plan view) of a DDR trace stays as published (check-ddr-measured.py rule 4): pour
# cut-backs never reach into this zone (new copper keeps 0.512 mm from DDR copper, so 0.11 mm remains to the pour)
DDR_REF = 0.25 + 0.002
_ZONE = {}
def ddr_keep_zone(objs):
    k = id(objs)
    if k not in _ZONE:
        from shapely.ops import unary_union
        _ZONE[k] = unary_union([o["geom"] for o in objs if o["kind"] == "trace" and o.get("ddr")]).buffer(DDR_REF, 8)
    return _ZONE[k]
