from shapely.geometry import box
# Pours cut back from new copper of other nets, as apply.py writes them (0.13 mm around every new trace, via and land of
# another net; pieces under 0.003 mm2 dropped). Board coordinates, on the copper model of design.edited().
from shapely.ops import unary_union
from model import carvable_pour, ddr_keep_zone

CLEAR = 0.13


def carve(objs, new):
    """objs: copper model (pours among them); new: new copper (traces, vias, lands) -> objs with the pours cut back"""
    out = []
    zone = ddr_keep_zone(objs)
    for o in objs:
        if o["kind"] == "pour" and carvable_pour(o["net"], o["geom"].area, o.get("ddr"), o["geom"], o["layers"][0]):
            L = o["layers"][0]
            nearby = o["geom"].buffer(CLEAR + 0.01)
            cutters = [n["geom"].buffer(CLEAR, 8) for n in new if L in n["layers"] and n["net"] != o["net"] and n["geom"].intersects(nearby)]
            if cutters:
                cu_ = unary_union(cutters); rest = o["geom"].difference(cu_.difference(zone.intersection(box(*cu_.bounds))))
                for p in getattr(rest, "geoms", [rest]):
                    if p.geom_type == "Polygon" and p.area >= 0.003:
                        out.append(dict(o, geom=p))
                continue
        out.append(o)
    return out
