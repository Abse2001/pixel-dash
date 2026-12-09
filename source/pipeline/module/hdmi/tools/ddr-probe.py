# fast check of new copper (copper json: fixed+routed; or route.FIXED when no arg) against check-ddr-measured rule 3
import sys,json,os; sys.path.insert(0,os.getcwd())
import route as R
from shapely.geometry import Point, LineString
from shapely.strtree import STRtree
R.CIRCUIT='../../../../index.circuit.json'
D=R.edited_cache()
isddr=lambda o: o.get("ddr") or o["net"].startswith("DDR_")
dd=[o for o in D["objs"] if isddr(o)]
caps=[o for o in D["objs"]+D["lands"] if o["kind"]=="pad" and str(o.get("ref","")).split(".")[0].startswith(("C_HS_","C_BULK_DDR","C_RETURN_DDR"))]
t=STRtree([o["geom"] for o in dd])
cu=json.load(open(sys.argv[1])) if len(sys.argv)>1 else dict(fixed=R.FIXED,routed=[])
bad=0
for src in ("fixed","routed"):
  for c in cu[src]:
    if c["kind"]=="via":
      g=Point(c["x"],c["y"]).buffer(0.15); lim=0.3; L=None
    else:
      g=LineString(c["pts"]).buffer(c["w"]/2); lim=0.5; L=c["layer"]
    for k in t.query(g.buffer(lim)):
      o=dd[int(k)]
      if o["net"]==c["net"]: continue
      if L and L not in o["layers"]: continue
      d=g.distance(o["geom"])
      if d<lim-1e-3: bad+=1; print(src,c["net"],c["kind"],c.get("layer",""),(c.get("x"),c.get("y")) if c["kind"]=="via" else c["pts"][:3],"->",o["net"],o["kind"],o["layers"],round(d,3))
    if c["kind"]=="via":
      for o in caps:
        if o["net"]!=c["net"] and g.distance(o["geom"])<0.2-1e-3: bad+=1; print(src,c["net"],"via near DDR cap",o.get("ref"),round(g.distance(o["geom"]),3))
print("DDR rule-3 violations:",bad)
