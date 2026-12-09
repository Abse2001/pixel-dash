# Stage 1 of the HDMI addition: the edited copper model (moved parts and their removed copper, moved ground vias,
# new parts with their lands, hand-placed escapes) and a placement check of every new land against other-net copper.
import json, math, os, sys
from shapely.geometry import Point, LineString, box
from shapely.strtree import STRtree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import *
from parts import PARTS, MOVED, FP, FP_OF_PART, pads_of, LIFT_NETS

REMOVE_VIA_NAMES_EXTRA = set()
J2_GND_VIA_MOVE = {}
# vias moved inside their own lands (board coordinates): C_HS_CPU_T18's VDDS_DDR via-in-pad slides 0.14 mm within the
# capacitor's land, opening the channel south of balls T3/U3/T4/U4 (the capacitor, its lands and its net are unchanged)
VIA_MOVE = {}
LIFT_SYSBOOT = os.environ.get("LIFT_SYSBOOT") == "1"


def vin_bottom_loop(g):
    """the bottom-side VIN_5V loop along the south and west edges (128.5 mm, necked to 0.1 mm in places): removed;
    VIN_5V reaches its loads through the inner3 plane (IR drop 82 mV of 100 mV). The J1 pin stubs stay."""
    return g["net"] == "VIN_5V" and g["layer"] == "bottom" and g.get("from") is None


def vin_south_leg(g):
    """the thin tapered south leg of the bottom VIN_5V loop under J2's south pads (x -13.94..-2.49): it crosses the
    TMDS stubs into the tab; the loop's north leg (y -12.7) and its two side runs keep VIN_5V joined"""
    if g["net"] != "VIN_5V" or g["layer"] != "bottom": return False
    pts = [p2b(q["x"], q["y"]) for q in g["pts"]]
    return all(-13.95 <= x <= -2.48 and -19.2 <= y <= -18.6 for x, y in pts)


def tab_pours():
    return []  # no tab: the board is the CM4 rectangle


def _tab_pours_rejected():
    """ground on inner1, inner2 and inner4 of the tab (0.3 mm from the tab edge); inner1/inner4 overlap the board's
    ground planes at the old edge, inner2 stops 0.3 mm short of the VDDS_DDR plane there"""
    from parts import TAB
    x0, y0, x1, y1 = TAB
    out = []
    for L, top in (("inner1", -19.5), ("inner2", -20.0), ("inner4", -19.5)):
        out.append(dict(geom=box(x0 + 0.3, y0 + 0.3, x1 - 0.3, top), net="GND", layers=[L], kind="pour", ref="tab", ddr=False, new=True))
    return out


def edited(circuit_path):
    cj, plan, routes, pn, objs, holes = load_board(circuit_path)
    moved = set(MOVED)
    # plan vias that belong to moved parts, plus extra ones; their board positions
    gone_vias = [v for v in plan["vias"] if any(v["name"].startswith(f"V_{m}_") for m in moved) or v["name"] in REMOVE_VIA_NAMES_EXTRA]
    # the LCD data lines (SYSBOOT straps) are routed again with the transmitter: their local escape traces and
    # mid-route vias go; ball vias (P_U1_*), strap-resistor vias and their inner pours stay
    if LIFT_SYSBOOT:
        gone_vias += [v for v in plan["vias"] if v["net"].startswith("SYSBOOT") and v["name"].startswith("V_SYSBOOT")]
    gone_vias += [v for v in plan["vias"] if v["net"] in LIFT_NETS and not v["name"].startswith("P_U1_")]
    gone_xy = [p2b(v["x"], v["y"]) for v in gone_vias]
    moved_pads = [o for o in objs if o["kind"] == "pad" and o["ref"].split(".")[0] in moved]
    moved_pad_geoms = [o["geom"] for o in moved_pads]
    # plan paths (local traces) that end on a removed via or a moved part's pad, and SYSBOOT4's escape
    def touches(pt):
        P = Point(pt)
        return any(math.hypot(pt[0] - x, pt[1] - y) < 0.02 for x, y in gone_xy) or any(g.distance(P) < 1e-3 for g in moved_pad_geoms)
    gone_paths = []
    for g in plan["paths"]:
        pts = [p2b(q["x"], q["y"]) for q in g["pts"]]
        if (LIFT_SYSBOOT and g["net"].startswith("SYSBOOT")) or g["net"] in LIFT_NETS or vin_bottom_loop(g) or touches(pts[0]) or touches(pts[-1]):
            gone_paths.append(g)
    gone_segs = set()
    for g in gone_paths:
        pts = [p2b(q["x"], q["y"]) for q in g["pts"]]
        for a, b in zip(pts, pts[1:]):
            gone_segs.add((g["net"], g["layer"], round(a[0], 3), round(a[1], 3), round(b[0], 3), round(b[1], 3)))
    # rendered segments of a removed path: every segment of that net and layer lying inside the path (its width + 0.03)
    gone_zone = {}
    for g in gone_paths:
        pts = [p2b(q["x"], q["y"]) for q in g["pts"]]
        z = (LineString(pts) if len(pts) > 1 else Point(pts[0])).buffer(g["w"] / 2 + 0.03, 8)
        k = (g["net"], g["layer"]); gone_zone[k] = z if k not in gone_zone else gone_zone[k].union(z)
    keep = []
    removed = dict(vias=0, segs=0, pads=0)
    for o in objs:
        if o["kind"] == "pad" and o["ref"].split(".")[0] in moved:
            removed["pads"] += 1; continue
        if o["kind"] == "via" and any(math.hypot(o["xy"][0] - x, o["xy"][1] - y) < 0.02 for x, y in gone_xy):
            removed["vias"] += 1; continue
        if o["kind"] == "trace" and o["net"] == "VIN_5V" and o["layers"] == ["bottom"] and o["geom"].bounds[3] < 15.0:
            removed["segs"] += 1; continue  # the VIN_5V bottom loop (the J1 stubs, north of y 15, stay)
        if o["kind"] == "trace" and (o["net"], o["layers"][0]) in gone_zone and gone_zone[(o["net"], o["layers"][0])].contains(o["geom"]):
            removed["segs"] += 1; continue
        keep.append(o)
    objs = keep
    for name, (nx, ny) in VIA_MOVE.items():
        v = next(v for v in plan["vias"] if v["name"] == name)
        x, y = p2b(v["x"], v["y"])
        for o in objs:
            if o["kind"] == "via" and math.hypot(o["xy"][0] - x, o["xy"][1] - y) < 0.02:
                o["xy"] = (nx, ny); o["geom"] = Point(nx, ny).buffer(0.15, 16); o["new"] = True
    # J2 ground vias moved further into their own pads
    for name, ny in J2_GND_VIA_MOVE.items():
        v = next(v for v in plan["vias"] if v["name"] == name)
        x, y = p2b(v["x"], v["y"])
        for o in objs:
            if o["kind"] == "via" and math.hypot(o["xy"][0] - x, o["xy"][1] - y) < 0.02:
                o["xy"] = (x, ny); o["geom"] = Point(x, ny).buffer(0.15, 16)
    # new and moved parts' lands
    lands = []
    plan_parts = {p["name"]: p for p in plan["parts"]}
    for name, (ptype, fp, x, y, rot, layer, nets) in PARTS.items():
        for pin, (ax, ay, w, h) in pads_of(fp, x, y, rot, layer).items():
            lands.append(dict(geom=box(ax - w / 2, ay - h / 2, ax + w / 2, ay + h / 2), net=nets.get(pin, f"NC:{name}.{pin}"), layers=[layer], kind="pad", ref=f"{name}.{pin}", ddr=False, new=True))
    for name, (x, y, rot, layer) in MOVED.items():
        p = plan_parts[name]
        for pin, (ax, ay, w, h) in pads_of(FP_OF_PART[p["part"]], x, y, rot, layer).items():
            from model import BYPASS_PARTS, BYPASS_GAP
            lands.append(dict(geom=box(ax - w / 2, ay - h / 2, ax + w / 2, ay + h / 2), net=p["nets"].get(pin, f"NC:{name}.{pin}"), layers=[layer], kind="pad", ref=f"{name}.{pin}", ddr=False, new=True,
                              gap=BYPASS_GAP if name.startswith(BYPASS_PARTS) else None))
    # the tab's ground pours keep 0.3 mm from copper of other nets already on their layer (the old edge strips)
    from shapely.ops import unary_union
    for t in tab_pours():
        L = t["layers"][0]
        other = [o["geom"] for o in objs if L in o["layers"] and o["net"] != "GND" and o["geom"].intersects(t["geom"].buffer(0.4))]
        g = t["geom"].difference(unary_union(other).buffer(0.3, 8)) if other else t["geom"]
        parts = [p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon" and p.area > 1.0]
        for p in parts: objs.append(dict(t, geom=p))
    return dict(cj=cj, plan=plan, routes=routes, pn=pn, objs=objs, holes=holes, lands=lands, removed=removed,
                gone_vias=[v["name"] for v in gone_vias], gone_paths=gone_paths)


def check_lands(D, extra=()):
    objs = D["objs"]
    bad = []
    new = D["lands"] + list(extra)
    for L in LAY:
        old = [o for o in objs if L in o["layers"]]
        tree = STRtree([o["geom"] for o in old])
        for n in [q for q in new if L in q["layers"]]:
            for k in tree.query(n["geom"].buffer(0.6)):
                o = old[int(k)]
                if o["net"] == n["net"]: continue
                need = 0.5 if o["ddr"] else (0.2 if o.get("gap") else 0.1)
                d = n["geom"].distance(o["geom"])
                if d < need - 1e-9 and not (o["kind"] == "pour" and not o["ddr"]):
                    bad.append((round(d, 3), need, L, n["ref"], n["net"], o["kind"], o["ref"], o["net"]))
        for i, a in enumerate([q for q in new if L in q["layers"]]):
            for b in [q for q in new if L in q["layers"]][:i]:
                if a["net"] != b["net"] and a["geom"].distance(b["geom"]) < 0.1:
                    bad.append((round(a["geom"].distance(b["geom"]), 3), 0.1, L, a["ref"], a["net"], "new", b["ref"], b["net"]))
    return sorted(bad)


if __name__ == "__main__":
    D = edited(sys.argv[1])
    print("removed", D["removed"], "vias", D["gone_vias"], "paths", len(D["gone_paths"]))
    bad = check_lands(D)
    print(len(bad), "land conflicts")
    for b in bad[:60]: print("  ", b)
