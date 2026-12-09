# usage: mkdrop.py copper.json -> prints DROP and ONLY_TASKS env json (conflicting nets dropped whole; GND tasks by nearby pieces)
import json, sys, os
sys.path.insert(0, os.getcwd())
import route as R
from shapely.geometry import Point, LineString
cu = json.load(open(sys.argv[1]))
extra = json.loads(sys.argv[2]) if len(sys.argv) > 2 else []
conf = cu["conflicts"] + cu["fails"] + extra
nets = {c.split(":")[0] for c in conf if not c.startswith("GND:")}
# kept copper that collides with the current fixed copper (fixed copper may have changed since the run)
def geom(c):
    return Point(c["x"], c["y"]).buffer(0.15) if c["kind"] == "via" else LineString(c["pts"]).buffer(c["w"] / 2)
def lay(c): return {"all"} if c["kind"] == "via" else {c["layer"]}
fx = [(geom(f), f["net"], lay(f)) for f in R.FIXED]
for c in cu["routed"]:
    if c["net"] == "GND" or c["net"] in nets: continue
    g = geom(c); L = lay(c)
    if any(n != c["net"] and ("all" in L or "all" in L2 or L & L2) and g.distance(fg) < 0.1 for fg, n, L2 in fx):
        nets.add(c["net"]); print("fixed clash:", c["net"], file=sys.stderr)
gnd_refs = [c.split(":", 1)[1] for c in conf if c.startswith("GND:")]
tl = R.tasks()
D = R.edited_cache()
lands = {o["ref"]: o for o in D["lands"]}
def pad(ref):
    if ref in lands: return lands[ref]["geom"]
    return next(q for q in D["objs"] if q["kind"] == "pad" and q.get("ref") == ref)["geom"]
drop = [[n, -1] for n in sorted(nets)]
for k, c in enumerate(cu["routed"]):
    if c["net"] != "GND": continue
    g = Point(c["x"], c["y"]).buffer(0.15) if c["kind"] == "via" else LineString(c["pts"]).buffer(c["w"] / 2)
    if any(g.distance(pad(r)) < 0.05 for r in gnd_refs): drop.append(["GND", k])
if os.environ.get("BOX"):
    from shapely.geometry import box as _box
    BX = _box(*json.loads(os.environ["BOX"]))
    PW = ("GND", "VDD", "VIN", "CM4_", "PMIC", "GPIO_IO", "HDMI_1V2", "VDDS")
    for c in cu["routed"]:
        if c["net"].startswith(PW): continue
        if geom(c).intersects(BX): nets.add(c["net"])
    drop = [[n, -1] for n in sorted(nets)] + [d for d in drop if d[0] == "GND"]
only = [t[0] + ":" + t[2][0][1] for t in tl if t[0] in nets] + ["GND:" + r for r in gnd_refs]
print(json.dumps(drop)); print(json.dumps(only))
