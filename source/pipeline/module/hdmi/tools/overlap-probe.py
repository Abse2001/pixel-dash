import json,sys
from shapely.geometry import Point,LineString
from shapely.strtree import STRtree
cu=json.load(open(sys.argv[1])); L=["top","inner1","inner2","inner3","inner4","bottom"]
obs=[]
for c in cu["fixed"]+cu["routed"]:
  if c["kind"]=="via": obs.append((Point(c["x"],c["y"]).buffer(0.15),c["net"],set(L),"via"))
  else: obs.append((LineString(c["pts"]).buffer(c["w"]/2),c["net"],{c["layer"]},"trace"))
t=STRtree([o[0] for o in obs]); seen=set()
for i,(g,n,ls,k) in enumerate(obs):
  for j in t.query(g.buffer(0.1)):
    j=int(j)
    if j<=i: continue
    g2,n2,ls2,k2=obs[j]
    if n2==n or not (ls&ls2): continue
    d=g.distance(g2)
    if d<0.099:
      p=g.buffer(0.06).intersection(g2.buffer(0.06)).centroid
      print(f"{n:16} {k:5} x {n2:16} {k2:5} {'/'.join(sorted(ls&ls2)) if len(ls&ls2)<6 else 'all'} d={d:.3f} at ({p.x:.2f},{p.y:.2f})")
