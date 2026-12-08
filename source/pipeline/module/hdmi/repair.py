# Find nets a pour cut-back splits (pours cut from the new copper of copper.json / argv[1], as apply.py does) and write
# repair connections: each cut-off piece joins its net's main piece again (hdmi/repair-tasks.json, routed by
# negotiate.py with REPAIR=... against all other copper held fixed and the pours already cut back).
import json, os, sys
from shapely.geometry import Point, LineString, mapping
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import route as R
from comps import components
from carve import carve
from model import LAY

from shapely.geometry import box
WIN = box(*json.loads(os.environ["REPAIR_WIN"])) if os.environ.get("REPAIR_WIN") else box(-24.0, -30.2, 6.0, -4.2)  # negotiate.setup window (-24.6, -30.8, 6.6, -3.6) less a margin
POWER = ("GND", "VDD", "VIN", "CM4_1V8", "CM4_3V3", "PMIC", "GPIO_IO", "HDMI_1V2", "VDDS")


def new_copper(cu, D):
    out = []
    for c in cu["fixed"] + cu["routed"]:
        if c["kind"] == "via":
            out.append(dict(geom=Point(c["x"], c["y"]).buffer(0.15, 16), net=c["net"], layers=list(LAY), kind="via", new=True))
        else:
            out.append(dict(geom=LineString(c["pts"]).buffer(c["w"] / 2, 8), net=c["net"], layers=[c["layer"]], kind="trace", new=True))
    return out + [dict(o, new=True) for o in D["lands"]]


def pieces(objs, net):
    return [c for c in components([o for o in objs if o["net"] == net], net) if any(o["kind"] in ("pad", "via") for o in c)]


def main():
    R.CIRCUIT = os.path.join(R.HERE, "../../../../index.circuit.json")
    D = R.edited_cache()
    cu = json.load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(R.HERE, "copper.json")))
    new = new_copper(cu, D)
    cut = carve(D["objs"], new)
    changed = {o["net"] for o in D["objs"] if o["kind"] == "pour"} - set()
    cut_nets = {o["net"] for o in cut if o["kind"] == "pour"} | {o["net"] for o in D["objs"] if o["kind"] == "pour"}
    lands, tasks = [], []
    k = 0
    cut_nets |= {o["net"] for o in new}  # and every net with new copper or new lands (connections the router left open)
    for net in sorted(n for n in cut_nets if n and not n.startswith(("DDR_", "NC"))):
        before = pieces(D["objs"] + new, net)
        after = pieces(cut + new, net)
        if len(after) <= len(before) and len(after) <= 1: continue  # also nets the router left split (verify.py)
        main_piece = max(after, key=lambda c: (any(not o.get("new") for o in c), sum(o["geom"].area for o in c)))
        print(f"{net}: {len(before)} -> {len(after)} pieces")
        for c in after:
            if c is main_piece: continue
            # start inside the router's window (negotiate.setup), from the piece's copper nearest the cut
            inside = [q for q in c if q["geom"].intersects(WIN)]
            if not inside:
                print("   piece outside the routing window:", [q.get("ref") for q in c if q["kind"] == "pad"][:3]); continue
            refs = []
            for o in inside:
                g = o["geom"].intersection(WIN)
                for gp in [p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon" and p.area > 1e-4]:
                    ref = f"REPAIR{k}"; k += 1; refs.append(ref)
                    lands.append(dict(ref=ref, net=net, layers=o["layers"], kind="pad", geom=mapping(gp),
                                      where=[round(v, 2) for v in o["geom"].centroid.coords[0]], pads=sorted({q.get("ref") for q in c if q["kind"] == "pad" and q.get("ref")})[:4]))
            if not refs: continue
            tasks.append([net, float(os.environ.get("REPAIR_W", 0.1)), refs])
            print("   piece", lands[-1]["where"], lands[-1]["pads"])
    json.dump(dict(lands=lands, tasks=tasks), open(os.path.join(R.HERE, "repair-tasks.json"), "w"), indent=1)
    print(len(tasks), "repair connections")


if __name__ == "__main__":
    main()
