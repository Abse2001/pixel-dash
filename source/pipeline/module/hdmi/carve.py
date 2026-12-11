from shapely.geometry import box
from shapely.strtree import STRtree
# Pours cut back from new copper of other nets, as apply.py writes them (0.13 mm around every new trace, via and land of
# another net; pieces under 0.003 mm2 dropped). Board coordinates, on the copper model of design.edited().
from shapely.ops import unary_union
from model import LAY, carvable_pour, ddr_keep_zone

CLEAR = 0.13


def carve(objs, new, *, cut_nets=None):
    """objs: copper model (pours among them); new: new copper (traces, vias, lands) -> objs with the pours cut back"""
    out = []
    zone = ddr_keep_zone(objs)
    by_layer = {layer: [c for c in new if layer in c["layers"]] for layer in LAY}
    trees = {layer: STRtree([c["geom"] for c in copper])
             for layer, copper in by_layer.items()}
    for o in objs:
        if o["kind"] == "pour" and carvable_pour(o["net"], o["geom"].area, o.get("ddr"), o["geom"], o["layers"][0]):
            L = o["layers"][0]
            nearby = o["geom"].buffer(CLEAR + 0.01)
            copper = by_layer[L]
            matches = trees[L].query(nearby, predicate="intersects")
            cutters = [copper[i]["geom"].buffer(CLEAR, 8) for i in sorted(matches)
                       if copper[i]["net"] != o["net"]]
            if cutters:
                if cut_nets is not None:
                    cut_nets.add(o["net"])
                cu_ = unary_union(cutters); rest = o["geom"].difference(cu_.difference(zone.intersection(box(*cu_.bounds))))
                for p in getattr(rest, "geoms", [rest]):
                    if p.geom_type == "Polygon" and p.area >= 0.003:
                        out.append(dict(o, geom=p))
                continue
        out.append(o)
    return out
