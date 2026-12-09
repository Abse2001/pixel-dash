# new copper (fixed+routed) vs published objs (excluding carvable pours) and lands, 0.1 mm (DDR 0.5/0.3 via probe separate)
import sys,json,os; sys.path.insert(0,os.getcwd())
import route as R
from model import carvable_pour
from shapely.geometry import Point, LineString
from shapely.strtree import STRtree
R.CIRCUIT='../../../../index.circuit.json'
D=R.edited_cache()
LAY=["top","inner1","inner2","inner3","inner4","bottom"]
cu=json.load(open(sys.argv[1]))
new=[]
for src in ("fixed","routed"):
  for c in cu[src]:
    if c["kind"]=="via": new.append((Point(c["x"],c["y"]).buffer(0.15),c["net"],set(LAY),src))
    else: new.append((LineString(c["pts"]).buffer(c["w"]/2),c["net"],{c["layer"]},src))
old=[o for o in D["objs"] if not (o["kind"]=="pour" and carvable_pour(o["net"],o["geom"].area,o.get("ddr"),o["geom"],o["layers"][0]))]+D["lands"]
from model import ddr_keep_zone
Z=ddr_keep_zone(D["objs"])
for o in D["objs"]:
  if o["kind"]=="pour" and carvable_pour(o["net"],o["geom"].area,o.get("ddr"),o["geom"],o["layers"][0]):
    part=o["geom"].intersection(Z)
    if not part.is_empty and part.area>1e-5: old.append(dict(o,geom=part,ref="pour-in-ddr-zone"))
t=STRtree([o["geom"] for o in old]); out=set()
for g,n,ls,src in new:
  for k in t.query(g.buffer(0.1)):
    o=old[int(k)]
    if o["net"]==n or not (ls & set(o["layers"])): continue
    d=g.distance(o["geom"])
    if d<0.1-2e-3:
      p=g.buffer(0.06).intersection(o["geom"].buffer(0.06)).centroid
      out.add((round(d,3),n,o["net"],o["kind"],str(o.get("ref","")),"/".join(sorted(ls & set(o["layers"]))) if len(ls)<6 else "via",src,(round(p.x,2),round(p.y,2)) if not p.is_empty else None))
for x in sorted(out): print(x)
print("new-vs-published:",len(out))
