import sys,os,json; sys.argv=[sys.argv[0]]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pocket-escapes.py')).read().split("order=sys.argv")[0])
r=json.load(open(os.environ['IN']))
def others(net,L):
  gs=[]
  for o in objs:
    if L in o["layers"] and o["net"]!=net: gs.append((o["geom"],0.5 if isddr(o) else CL))
  for n,v in r.items():
    if n==net: continue
    for l,pts in v["segs"]:
      if l==L: gs.append((LineString(pts).buffer(W/2),CL))
    gs.append((Point(v["exit"]).buffer(0.15),CL))
    for m in v.get("vias",[]): gs.append((Point(m).buffer(0.15),CL))
  return gs
def ok(seg,gs):
  t=LineString(seg).buffer(W/2)
  return all(t.distance(g)>=c-1e-6 for g,c in gs)
for it in range(2):
  for net,v in r.items():
    new=[]
    for l,pts in v["segs"]:
      gs=[(g,c) for g,c in others(net,l) if g.distance(LineString(pts))<1.0]
      out=[pts[0]]; i=0
      while i<len(pts)-1:
        j=len(pts)-1
        while j>i+1 and not ok([pts[i],pts[j]],gs): j-=1
        out.append(pts[j]); i=j
      new.append([l,out])
    v["segs"]=new
for n,v in r.items(): print(n,[(l,len(p)) for l,p in v["segs"]], round(sum(LineString(p).length for l,p in v["segs"]),2))
json.dump(r,open(os.environ['OUTS'],'w'))
