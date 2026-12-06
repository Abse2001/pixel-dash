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
from design import REMOVE_VIA_NAMES_EXTRA, J2_GND_VIA_MOVE

HERE = os.path.dirname(os.path.abspath(__file__)); MOD = os.path.dirname(HERE)
CLEAR = 0.13  # pour pull-back from new copper (0.10 mm rule + margin)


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
        if v["name"] in J2_GND_VIA_MOVE:
            v["y"] = round(J2_GND_VIA_MOVE[v["name"]] + CY, 6)
    # parts
    byname = {p["name"]: p for p in plan["parts"]}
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
    for name, (ptype, fp, x, y, rot, layer, nets) in PARTS.items():
        for pin, (ax, ay, w, h) in pads_of(fp, x, y, rot, layer).items():
            newcu[layer].append((nets.get(pin, "NC"), box(ax - w / 2, ay - h / 2, ax + w / 2, ay + h / 2)))
    for name, (x, y, rot, layer) in MOVED.items():
        p = byname[name]
        for pin, (ax, ay, w, h) in pads_of(FP_OF_PART[p["part"]], x, y, rot).items():
            newcu[layer].append((p["nets"].get(pin, "NC"), box(ax - w / 2, ay - h / 2, ax + w / 2, ay + h / 2)))
    # the tab: board outline and its ground pours
    plan["outline"] = [dict(zip("xy", b2p(x, y))) for x, y in OUTLINE]
    for o in design.tab_pours():
        p = o["geom"]
        pours.append(dict(layer=o["layers"][0], net="GND", outer=[dict(zip("xy", b2p(x, y))) for x, y in p.exterior.coords[:-1]], holes=[], area=p.area))
    # pours: cut back from new copper of other nets (in plan coordinates)
    out = []
    ncut = 0
    for q in pours:
        if q["net"].startswith("DDR_"):
            out.append(q); continue
        poly = Polygon([(v["x"] - CX, v["y"] - CY) for v in q["outer"]], [[(v["x"] - CX, v["y"] - CY) for v in h] for h in q["holes"]])
        cut = [g.buffer(CLEAR, 8) for n, g in newcu[q["layer"]] if n != q["net"] and g.intersects(poly.buffer(CLEAR + 0.01))]
        if not cut:
            out.append(q); continue
        ncut += 1
        rest = poly.buffer(0).difference(unary_union(cut))
        for p in getattr(rest, "geoms", [rest]):
            if p.is_empty or p.geom_type != "Polygon" or p.area < 0.003: continue
            p = p.buffer(0)
            out.append(dict(layer=q["layer"], net=q["net"], outer=[dict(x=round(x + CX, 6), y=round(y + CY, 6)) for x, y in p.exterior.coords[:-1]],
                            holes=[[dict(x=round(x + CX, 6), y=round(y + CY, 6)) for x, y in h.coords[:-1]] for h in p.interiors], area=p.area))
    print(f"pours: {len(pours)} -> {len(out)} ({ncut} cut back)")
    json.dump(plan, open(MOD + "/plan.json", "w"), indent=1)
    json.dump(out, open(MOD + "/pours.json", "w"))
    print("plan:", len(plan["parts"]), "parts,", len(plan["vias"]), "vias,", len(plan["paths"]), "paths")


if __name__ == "__main__":
    main()
