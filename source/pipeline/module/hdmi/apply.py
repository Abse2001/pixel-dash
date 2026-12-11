# Stage 3: write the HDMI addition into the pipeline inputs: plan.json (parts, vias, local traces, ball nets, J2 pin
# roles) and pours.json (pours of other nets cut back from the new copper; pour pieces left without any pad, via or
# trace of their net removed). Reads hdmi/base/*.json.gz (the published board) and hdmi/copper.json.
import json, math, os, sys
from shapely.geometry import Polygon, MultiPolygon, Point, LineString, box
from shapely.ops import unary_union
from shapely.strtree import STRtree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import base, b2p, p2b, CX, CY, J2_HDMI, U1_HDMI, LAY
from parts import PARTS, MOVED, FP, FP_OF_PART, pads_of, OUTLINE
from design import REMOVE_VIA_NAMES_EXTRA, J2_GND_VIA_MOVE, VIA_MOVE

HERE = os.path.dirname(os.path.abspath(__file__)); MOD = os.path.dirname(HERE)
CLEAR = 0.13  # pour pull-back from new copper (0.10 mm rule + margin)


def valid_parts(g):
    """polygons of g in plan coordinates, rounded to 1 nm as the pipeline stores them, each valid after rounding
    (a ring touching itself at a point after rounding is split into valid pieces)"""
    from shapely import set_precision, make_valid
    out = []
    for p in getattr(g, "geoms", [g]):
        if p.is_empty or p.geom_type != "Polygon" or p.area < 0.003: continue
        r = Polygon([(round(x + CX, 6), round(y + CY, 6)) for x, y in p.exterior.coords], [[(round(x + CX, 6), round(y + CY, 6)) for x, y in h.coords] for h in p.interiors])
        if not r.is_valid:
            r = set_precision(make_valid(r), 1e-6)
        for s in getattr(r, "geoms", [r]):
            if s.geom_type == "Polygon" and not s.is_empty and s.area >= 0.003 and s.is_valid: out.append(s)
    return out


def main():
    plan, pours = base("plan"), base("pours")
    cu = json.load(open(HERE + "/copper.json"))
    import design
    D = design.edited(os.path.join(MOD, "../../../index.circuit.json"))
    gone = set(D["gone_vias"])
    gp = set(id(g) for g in D["gone_paths"])
    gone_paths = [json.dumps(g, sort_keys=True) for g in D["gone_paths"]]
    plan["vias"] = [v for v in plan["vias"] if v["name"] not in gone]
    plan["paths"] = [g for g in plan["paths"] if json.dumps(g, sort_keys=True) not in gone_paths]
    for v in plan["vias"]:
        if v["name"] in VIA_MOVE:
            v["x"], v["y"] = (round(c, 6) for c in b2p(*VIA_MOVE[v["name"]]))
    for v in plan["vias"]:
        if v["name"] in J2_GND_VIA_MOVE:
            v["y"] = round(J2_GND_VIA_MOVE[v["name"]] + CY, 6)
    # parts
    byname = {p["name"]: p for p in plan["parts"]}
    # Keep the branch's in-stock feedback divider when replaying the published plan.
    byname["R_CM4_3V3_FB1"]["part"] = "R16K2_0P1_0402"
    byname["R_CM4_3V3_FB2"]["part"] = "R3K6_0P1_0402"
    for name, (x, y, rot, layer) in MOVED.items():
        p = byname[name]; px, py = b2p(x, y); p.update(x=px, y=py, rot=rot, layer=layer)
        p.pop("ddrOutsideBounds", None)
    for name, (ptype, fp, x, y, rot, layer, nets) in PARTS.items():
        px, py = b2p(x, y)
        plan["parts"].append(dict(name=name, part=ptype, x=px, y=py, rot=rot, layer=layer, nets=nets))
    for p in plan["parts"]:  # the old box rule's field is replaced by the measured freeze rule
        p.pop("ddrOutsideBounds", None)
    # nets of the balls and J2 pins now in use
    for k, n in U1_HDMI.items(): plan["ballNet"][k] = n
    for p in plan["pins"]:
        k = f"{p['conn']}.{p['pin']}"
        if k in J2_HDMI: p["role"] = J2_HDMI[k]
    if "U1.R5" in plan.get("unassigned", []):
        plan["unassigned"] = [u for u in plan["unassigned"] if u not in U1_HDMI]
    # copper
    newcu = {L: [] for L in LAY}
    k = 0
    for c in cu["fixed"] + cu["routed"]:
        if c["kind"] == "via":
            x, y = b2p(c["x"], c["y"])
            plan["vias"].append(dict(name=f"V_HDMI_{k}", x=x, y=y, net=c["net"], d=0.3, hole=0.1)); k += 1
            g = Point(c["x"], c["y"]).buffer(0.15, 16)
            for L in LAY: newcu[L].append((c["net"], g))
        else:
            pts = [dict(zip("xy", b2p(px, py))) for px, py in c["pts"]]
            plan["paths"].append(dict(net=c["net"], layer=c["layer"], w=c["w"], pts=pts))
            newcu[c["layer"]].append((c["net"], LineString(c["pts"]).buffer(c["w"] / 2, 8)))
    for name, (mx, my) in VIA_MOVE.items():  # a moved via cuts the pours of other nets like new copper
        net = next(v["net"] for v in plan["vias"] if v["name"] == name)
        for L in LAY: newcu[L].append((net, Point(mx, my).buffer(0.15, 16)))
    for name, (ptype, fp, x, y, rot, layer, nets) in PARTS.items():
        for pin, (ax, ay, w, h) in pads_of(fp, x, y, rot, layer).items():
            newcu[layer].append((nets.get(pin, "NC"), box(ax - w / 2, ay - h / 2, ax + w / 2, ay + h / 2)))
    for name, (x, y, rot, layer) in MOVED.items():
        p = byname[name]
        for pin, (ax, ay, w, h) in pads_of(FP_OF_PART[p["part"]], x, y, rot, layer).items():
            newcu[layer].append((p["nets"].get(pin, "NC"), box(ax - w / 2, ay - h / 2, ax + w / 2, ay + h / 2)))
    # the tab: board outline and its ground pours
    plan["outline"] = [dict(zip("xy", b2p(x, y))) for x, y in OUTLINE]
    for o in [o for o in D["objs"] if o.get("ref") == "tab"]:
        p = o["geom"]
        pours.append(dict(layer=o["layers"][0], net="GND", outer=[dict(zip("xy", b2p(x, y))) for x, y in p.exterior.coords[:-1]], holes=[], area=p.area))
    # pours: cut back from new copper of other nets (in plan coordinates)
    out = []
    ncut = 0
    from model import ddr_keep_zone
    zone = ddr_keep_zone(D["objs"])
    copper_by_layer = {
        layer: STRtree([geometry for _, geometry in copper])
        for layer, copper in newcu.items()
    }
    for q in pours:
        from model import carvable_pour
        if not carvable_pour(q["net"], 0, False, Polygon([(v["x"] - CX, v["y"] - CY) for v in q["outer"]]).buffer(0), q["layer"]):
            out.append(q); continue  # DDR pours and narrow inner strips are never cut (negotiate.CARVE_MIN_AREA)
        poly = Polygon([(v["x"] - CX, v["y"] - CY) for v in q["outer"]], [[(v["x"] - CX, v["y"] - CY) for v in h] for h in q["holes"]])
        nearby = poly.buffer(CLEAR + 0.01)
        layer = q["layer"]
        copper = newcu[layer]
        matches = copper_by_layer[layer].query(nearby, predicate="intersects")
        # Keep the original cutter order so rebuilding yields the same pour records.
        cut = [copper[i][1].buffer(CLEAR, 8) for i in sorted(matches)
               if copper[i][0] != q["net"]]
        if not cut:
            out.append(q); continue
        ncut += 1
        cu_ = unary_union(cut); rest = poly.buffer(0).difference(cu_.difference(zone.intersection(box(*cu_.bounds))))
        for p in valid_parts(rest):
            out.append(dict(layer=q["layer"], net=q["net"], outer=[dict(x=x, y=y) for x, y in p.exterior.coords[:-1]],
                            holes=[[dict(x=x, y=y) for x, y in h.coords[:-1]] for h in p.interiors], area=p.area))
    print(f"pours: {len(pours)} -> {len(out)} ({ncut} cut back)")
    # the planner's pad model (check.ts compares rendered pads with it): the published model, moved parts at their new
    # lands, new parts added (plan coordinates)
    model = json.load(open(MOD + "/local-carrier-pending.json"))["model"]
    gone_refs = set(MOVED)
    model["items"] = [q for q in model["items"] if not (q.get("ref") and q["ref"].split(".")[0] in gone_refs)]
    model["bodies"] = [b for b in model["bodies"] if b.get("ref") not in gone_refs]
    def pad_items(name, fp, x, y, rot, layer, nets):
        for pin, (ax, ay, w, h) in pads_of(fp, x, y, rot, layer).items():
            pts = [dict(zip("xy", b2p(ax + sx * w / 2, ay + sy * h / 2))) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            model["items"].append(dict(pts=pts, r=0, layers=[layer], net=nets.get(pin, "NC"), kind="pad", ref=f"{name}.{pin}"))
    for name, (ptype, fp, x, y, rot, layer, nets) in PARTS.items(): pad_items(name, fp, x, y, rot, layer, nets)
    for name, (x, y, rot, layer) in MOVED.items(): pad_items(name, FP_OF_PART[byname[name]["part"]], x, y, rot, layer, byname[name]["nets"])
    json.dump(model, open(MOD + "/plan-items.json", "w"))
    json.dump(plan, open(MOD + "/plan.json", "w"), indent=1)
    json.dump(out, open(MOD + "/pours.json", "w"))
    print("plan:", len(plan["parts"]), "parts,", len(plan["vias"]), "vias,", len(plan["paths"]), "paths")


if __name__ == "__main__":
    main()
