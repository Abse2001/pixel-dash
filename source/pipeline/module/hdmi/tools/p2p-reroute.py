# exact-geometry single-net router: removes NET's routed copper from a copper json and reconnects the net's pieces
# on a 0.025 mm grid with every other copper as an obstacle (0.1 mm; DDR 0.5 trace / 0.3 via; small pours are hard)
import sys,json,os,heapq; sys.path.insert(0,os.getcwd())
import numpy as np, shapely
import route as R
from model import carvable_pour, ddr_keep_zone
from shapely.geometry import Point, LineString, box
from shapely.ops import unary_union
R.CIRCUIT='../../../../index.circuit.json'
D=R.edited_cache()
cu=json.load(open(sys.argv[1])); NET=sys.argv[2]; OUT=sys.argv[3]
LAY=["top","inner1","inner2","inner3","inner4","bottom"]; USE=[0,1,3,4,5]
X0,X1,Y0,Y1=[float(v) for v in os.environ["WIN"].split(",")]; H=0.025; W=0.1; CL=0.1
STRIP=float(os.environ.get("STRIP_MAX",10))
WINB=box(X0-1,Y0-1,X1+1,Y1+1); Z=ddr_keep_zone(D["objs"])
isddr=lambda o: o.get("ddr") or o["net"].startswith("DDR_")
objs=[]
for o in D["objs"]+D["lands"]:
  if not o["geom"].intersects(WINB): continue
  if o["kind"]=="pour" and carvable_pour(o["net"],o["geom"].area,o.get("ddr"),o["geom"],o["layers"][0]) and o["geom"].area>=STRIP:
    g=o["geom"].intersection(Z)
    if g.is_empty or g.area<1e-6: continue
    o=dict(o,geom=g)
  objs.append(o)
def cg(c): return Point(c["x"],c["y"]).buffer(0.15) if c["kind"]=="via" else LineString(c["pts"]).buffer(c["w"]/2)
keep=[c for c in cu["routed"] if c["net"]!=NET]
for c in cu["fixed"]+keep:
  g=cg(c)
  if g.intersects(WINB): objs.append(dict(net=c["net"],kind=c["kind"],geom=g,layers=LAY if c["kind"]=="via" else [c["layer"]]))
mine=[o for o in objs if o["net"]==NET and o["kind"]!="pour"]
# components of own copper
par=list(range(len(mine)))
def f(a):
  while par[a]!=a: par[a]=par[par[a]]; a=par[a]
  return a
for a in range(len(mine)):
  for b in range(a):
    if set(mine[a]["layers"])&set(mine[b]["layers"]) and mine[a]["geom"].distance(mine[b]["geom"])<1e-6: par[f(a)]=f(b)
comps={}
for a in range(len(mine)): comps.setdefault(f(a),[]).append(mine[a])
comps=list(comps.values()); print("components",len(comps),[[ (o["kind"],o.get("ref"),[round(v,2) for v in o["geom"].centroid.coords[0]]) for o in c][:3] for c in comps],flush=True)
xs=np.arange(X0,X1+1e-9,H); ys=np.arange(Y0,Y1+1e-9,H); XX,YY=np.meshgrid(xs,ys); ny,nx=XX.shape
def mask(gs):
  if not gs: return np.zeros(XX.shape,bool)
  u=unary_union(gs); shapely.prepare(u); return shapely.contains_xy(u,XX,YY)|shapely.intersects_xy(u,XX,YY)
B={L:mask([o["geom"].buffer((0.5 if isddr(o) else CL)+W/2,16) for o in objs if LAY[L] in o["layers"] and o["net"]!=NET]) for L in USE}
def vneed(o):
  need=0.3 if isddr(o) else CL
  if str(o.get("ref","")).split(".")[0].startswith(("C_HS_","C_BULK_DDR","C_RETURN_DDR")): need=max(need,0.2)
  return need
VB=mask([o["geom"].buffer(vneed(o)+0.15,16) for o in objs if o["net"]!=NET])
def cmask(c,L):
  return mask([o["geom"].buffer(-0.04) if o["kind"]!="via" else o["geom"].buffer(-0.1) for o in c if LAY[L] in o["layers"]])
new=[]
def join(src,dst):
  S={L:cmask(src,L) for L in USE}; G={L:cmask(dst,L) for L in USE}
  pq=[];seen={};prev={}
  for L in USE:
    for j,i in zip(*np.nonzero(S[L]&~B[L])): k=(L,int(j),int(i)); seen[k]=0; pq.append((0,k))
  heapq.heapify(pq)
  D8=[(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]
  while pq:
    c,k=heapq.heappop(pq)
    if c>seen.get(k,1e9): continue
    L,j,i=k
    if G[L][j,i]:
      path=[k]
      while path[-1] in prev: path.append(prev[path[-1]])
      return path[::-1]
    if not VB[j,i]:
      for L2 in USE:
        if L2!=L and not B[L2][j,i]:
          nk=(L2,j,i); nc=c+12
          if nc<seen.get(nk,1e9): seen[nk]=nc; prev[nk]=k; heapq.heappush(pq,(nc,nk))
    for dj,di in D8:
      jj,ii=j+dj,i+di
      if not(0<=jj<ny and 0<=ii<nx) or B[L][jj,ii]: continue
      nk=(L,jj,ii); nc=c+(1.414 if dj and di else 1)
      if nc<seen.get(nk,1e9): seen[nk]=nc; prev[nk]=k; heapq.heappush(pq,(nc,nk))
  for L in USE:
    ks=[k for k in seen if k[0]==L]
    if ks: print("  reach",LAY[L],len(ks),"x",round(float(xs[min(k[2] for k in ks)]),2),round(float(xs[max(k[2] for k in ks)]),2),"y",round(float(ys[min(k[1] for k in ks)]),2),round(float(ys[max(k[1] for k in ks)]),2),"goalcells",int(G[L].sum()),"goalfree",int((G[L]&~B[L]).sum()))
  return None
def simplify(pts):
  out=[pts[0]]
  for a,b in zip(pts[1:],pts[2:]):
    p=out[-1]; d1=(a[0]-p[0],a[1]-p[1]); d2=(b[0]-a[0],b[1]-a[1])
    if abs(d1[0]*d2[1]-d1[1]*d2[0])>1e-9: out.append(a)
  out.append(pts[-1]); return out
ok=True
while len(comps)>1:
  comps.sort(key=lambda c: min(o["geom"].centroid.x for o in c))
  src=comps[0]; best=None
  for d in comps[1:]:
    p=join(src,d)
    if p is not None: best=(p,d); break
  if best is None: print("FAIL join from",[o.get("ref") for o in src]); ok=False; break
  p,d=best; runs=[];cur=None
  for L,j,i in p:
    q=(round(float(xs[i]),4),round(float(ys[j]),4))
    if cur is None or cur[0]!=L: cur=[L,[q]]; runs.append(cur)
    else: cur[1].append(q)
  add=[]
  for a,b in zip(runs,runs[1:]):
    v=dict(kind="via",net=NET,x=b[1][0][0],y=b[1][0][1]); new.append(v); add.append(dict(net=NET,kind="via",geom=cg(v),layers=LAY))
  for L,pts in runs:
    pts=simplify(pts) if len(pts)>1 else pts
    if len(pts)>=2:
      t=dict(kind="trace",net=NET,layer=LAY[L],pts=[list(q) for q in pts],w=W); new.append(t); add.append(dict(net=NET,kind="trace",geom=cg(t),layers=[LAY[L]]))
  print("joined",[(LAY[L],len(pts)) for L,pts in runs],flush=True)
  comps=[c for c in comps if c is not src and c is not d]+[src+d+add]
if ok:
  cu["routed"]=keep+new; cu["conflicts"]=[]; cu["fails"]=[]; json.dump(cu,open(OUT,"w")); print("OK",OUT)
