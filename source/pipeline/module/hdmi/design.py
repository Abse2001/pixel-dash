# Stage 1 of the HDMI addition: the edited copper model (moved parts and their removed copper, moved ground vias,
# new parts with their lands, hand-placed escapes) and a placement check of every new land against other-net copper.
import json, math, os, sys
from shapely.geometry import Point, LineString, box
from shapely.strtree import STRtree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import *
from parts import PARTS, MOVED, FP, FP_OF_PART, pads_of

REMOVE_VIA_NAMES_EXTRA = {"V_SYSBOOT4_496"}
J2_GND_VIA_MOVE = {f"V_J2_pin{k}": -18.55 for k in (98, 92, 86, 80, 74, 68, 62, 56)}
# J2 pin 61 (ground, north row) lies under the transmitter's east lands: its via goes, a bottom stub in the connector
# gap joins its pad to pin 55's (ground) pad and via
REMOVE_VIA_NAMES_EXTRA = REMOVE_VIA_NAMES_EXTRA | {"V_J2_pin61"}


def edited(circuit_path):
    cj, plan, routes, pn, objs, holes = load_board(circuit_path)
    moved = set(MOVED)
    # plan vias that belong to moved parts, plus extra ones; their board positions
    gone_vias = [v for v in plan["vias"] if any(v["name"].startswith(f"V_{m}_") for m in moved) or v["name"] in REMOVE_VIA_NAMES_EXTRA]
    # the LCD data lines (SYSBOOT straps) are routed again with the transmitter: their local escape traces and
    # mid-route vias go; ball vias (P_U1_*), strap-resistor vias and their inner pours stay
    gone_vias += [v for v in plan["vias"] if v["net"].startswith("SYSBOOT") and v["name"].startswith("V_SYSBOOT")]
    # the stray GPIO_IO stitch via under the transmitter's north-east corner
    gone_vias += [v for v in plan["vias"] if v["net"] == "GPIO_IO" and abs(v["x"] - CX + 4.9) < 0.02 and abs(v["y"] - CY + 9.29) < 0.02]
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
        if g["net"].startswith("SYSBOOT") or touches(pts[0]) or touches(pts[-1]):
            gone_paths.append(g)
    gone_segs = set()
    for g in gone_paths:
        pts = [p2b(q["x"], q["y"]) for q in g["pts"]]
        for a, b in zip(pts, pts[1:]):
            gone_segs.add((g["net"], g["layer"], round(a[0], 3), round(a[1], 3), round(b[0], 3), round(b[1], 3)))
    keep = []
    removed = dict(vias=0, segs=0, pads=0)
    for o in objs:
        if o["kind"] == "pad" and o["ref"].split(".")[0] in moved:
            removed["pads"] += 1; continue
        if o["kind"] == "via" and any(math.hypot(o["xy"][0] - x, o["xy"][1] - y) < 0.02 for x, y in gone_xy):
            removed["vias"] += 1; continue
        if o["kind"] == "trace":
            ls = o["geom"]
            hit = False
            for (net, layer, ax, ay, bx, by) in gone_segs:
                if o["net"] == net and o["layers"][0] == layer:
                    seg = LineString([(ax, ay), (bx, by)])
                    if ls.hausdorff_distance(seg.buffer((ls.area / max(seg.length, 1e-6)) / 2 if seg.length else 0.05)) < 0.03:
                        hit = True; break
            if hit:
                removed["segs"] += 1; continue
        keep.append(o)
    objs = keep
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
        for pin, (ax, ay, w, h) in pads_of(fp, x, y, rot).items():
            lands.append(dict(geom=box(ax - w / 2, ay - h / 2, ax + w / 2, ay + h / 2), net=nets.get(pin, f"NC:{name}.{pin}"), layers=[layer], kind="pad", ref=f"{name}.{pin}", ddr=False, new=True))
    for name, (x, y, rot, layer) in MOVED.items():
        p = plan_parts[name]
        for pin, (ax, ay, w, h) in pads_of(FP_OF_PART[p["part"]], x, y, rot).items():
            lands.append(dict(geom=box(ax - w / 2, ay - h / 2, ax + w / 2, ay + h / 2), net=p["nets"].get(pin, f"NC:{name}.{pin}"), layers=[layer], kind="pad", ref=f"{name}.{pin}", ddr=False, new=True))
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
                need = 0.5 if o["ddr"] else 0.1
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
