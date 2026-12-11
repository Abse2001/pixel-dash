# Fast pre-build checks of a routing result (hdmi/copper.json or argv[1]) on the router's copper model:
#  - every net touched by the HDMI work (new lands, fixed or routed copper, moved parts) is one connected piece,
#    counting published copper (traces, vias, pours) — except pieces that were already separate on the published board
#  - new copper keeps 0.1 mm from other-net copper on its layer (new vs new and new vs published)
import json, os, sys
from shapely.geometry import box, Point, LineString
from shapely.strtree import STRtree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import route as R
from comps import components
from model import LAY

R.CIRCUIT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../index.circuit.json")
D = R.edited_cache()
cu = json.load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(R.HERE, "copper.json")))
new = []
for c in cu["fixed"] + cu["routed"]:
    if c["kind"] == "via":
        new.append(dict(geom=Point(c["x"], c["y"]).buffer(0.15, 16), net=c["net"], layers=list(LAY), kind="via", new=True))
    else:
        new.append(dict(geom=LineString(c["pts"]).buffer(c["w"] / 2, 8), net=c["net"], layers=[c["layer"]], kind="trace", new=True))
lands = [dict(o, new=True) for o in D["lands"]]
cutting_copper = new + lands
# pours cut back from new copper of other nets exactly as apply.py does (0.13 mm), then split into pieces
from model import carvable_pour, ddr_keep_zone
_zone = ddr_keep_zone(D["objs"])
from shapely.ops import unary_union
cut_objs = []
cut_nets = set()
for o in D["objs"]:
    if o["kind"] == "pour" and carvable_pour(o["net"], o["geom"].area, o.get("ddr"), o["geom"], o["layers"][0]):
        L = o["layers"][0]
        nearby = o["geom"].buffer(0.14)
        cutters = [n["geom"].buffer(0.13, 8) for n in cutting_copper if L in n["layers"] and n["net"] != o["net"] and n["geom"].intersects(nearby)]
        if cutters:
            cut_nets.add(o["net"])
            cu_ = unary_union(cutters); rest = o["geom"].difference(cu_.difference(_zone.intersection(box(*cu_.bounds))))
            for p in getattr(rest, "geoms", [rest]):
                if p.geom_type == "Polygon" and p.area >= 0.003: cut_objs.append(dict(o, geom=p))
            continue
    cut_objs.append(o)
D["objs"] = cut_objs
nets = {o["net"] for o in new + lands} | cut_nets
allobjs = D["objs"] + lands + new
bad = []
base_pieces = {}
for net in sorted(nets):
    if net.startswith("NC"): continue
    objs = [o for o in allobjs if o["net"] == net]
    cs = components(objs, net)
    pieces = [c for c in cs if any(o.get("kind") in ("pad", "via") or o.get("new") for o in c)]
    if len(pieces) > 1:
        # pieces holding only published copper that was a separate piece on the published board are not ours
        withnew = [c for c in pieces if any(o.get("new") for o in c)]
        if (len(withnew) >= 1 or net in cut_nets) and len(pieces) > 1:
            desc = [sorted({o.get("ref") or o["kind"] for o in c if o.get("kind") == "pad"})[:3] for c in pieces]
            bad.append((net, len(pieces), desc))
print("nets checked:", len(nets))
for b in bad: print("SPLIT", b)
# spacing
viol = []
for L in LAY:
    olds = [o for o in D["objs"] + lands if L in o["layers"]]
    t = STRtree([o["geom"] for o in olds])
    news = [o for o in new if L in o["layers"]]
    for n in news:
        for k in t.query(n["geom"].buffer(0.1)):
            o = olds[int(k)]
            if o["net"] == n["net"]: continue
            d = n["geom"].distance(o["geom"])
            if d < 0.1 - 2e-3: viol.append((round(d, 3), L, n["net"], o["net"], o["kind"], o.get("ref")))
    new_tree = STRtree([o["geom"] for o in news])
    for i, a in enumerate(news):
        xmin, ymin, xmax, ymax = a["geom"].bounds
        nearby = box(xmin - 0.1, ymin - 0.1, xmax + 0.1, ymax + 0.1)
        for k in new_tree.query(nearby):
            j = int(k)
            if j >= i or a["net"] == news[j]["net"]:
                continue
            b = news[j]
            d = a["geom"].distance(b["geom"])
            if d < 0.1 - 2e-3:
                viol.append((round(d, 3), L, a["net"], b["net"], "new", ""))
for v in sorted(set(viol))[:30]: print("SPACING", v)
print("splits", len(bad), "spacing violations", len(set(viol)))
sys.exit(1 if bad or viol else 0)
