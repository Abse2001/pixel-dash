# hand escape finder for the CPU LCD pocket: exact-geometry grid A* per net, sequential, layers top..bottom
import sys,json,os,heapq,itertools; sys.path.insert(0,os.getcwd())
import numpy as np, shapely
import route as R
from model import carvable_pour, ddr_keep_zone
from shapely.geometry import Point, LineString, box
from shapely.ops import unary_union
R.CIRCUIT='../../../../index.circuit.json'
D=R.edited_cache()
LAY=["top","inner1","inner2","inner3","inner4","bottom"]; USE=[0,1,3,4,5]
X0,X1,Y0,Y1=-2.0,6.0,-12.2,-5.6; H=0.025; W=0.1; CL=0.1
WIN=box(X0-1,Y0-1,X1+1,Y1+1)
Z=ddr_keep_zone(D["objs"])
isddr=lambda o: o.get("ddr") or o["net"].startswith("DDR_")
objs=[]
for o in D["objs"]+D["lands"]+R.fixed_objs():
  if not o["geom"].intersects(WIN): continue
  if o["kind"]=="pour" and carvable_pour(o["net"],o["geom"].area,o.get("ddr"),o["geom"],o["layers"][0]):
    g=o["geom"].intersection(Z)
    if g.is_empty or g.area<1e-6: continue
    o=dict(o,geom=g)
  objs.append(o)
xs=np.arange(X0,X1+1e-9,H); ys=np.arange(Y0,Y1+1e-9,H); XX,YY=np.meshgrid(xs,ys)
def blocked(net,L,extra=()):
  gs=[o["geom"].buffer((0.5 if isddr(o) else CL)+W/2,4) for o in objs if L in o["layers"] and o["net"]!=net]
  gs+=[g.buffer(CL+W/2,4) for (n,l,g) in extra if n!=net and (l==L or l=="all")]
  u=unary_union(gs); shapely.prepare(u)
  return shapely.contains_xy(u,XX,YY)|shapely.intersects_xy(u,XX,YY)
EXITS=[]
def viaok(net,x,y,extra=()):
  v=Point(x,y).buffer(0.15)
  for o in objs:
    if o["net"]==net: continue
    need=float(os.environ.get("EXIT_DDR",0.3)) if isddr(o) else CL
    if str(o.get("ref","")).split(".")[0].startswith(("C_HS_","C_BULK_DDR","C_RETURN_DDR")): need=max(need,0.2)
    if v.distance(o["geom"])<need: return False
  if any(Point(x,y).distance(Point(q))<float(os.environ.get("EXIT_SEP",0.65)) for q in EXITS): return False
  return all(n==net or v.distance(g)>=CL for n,l,g in extra)
def viamask(net,extra=()):
  gs=[]
  for o in objs:
    if o["net"]==net: continue
    need=0.3 if isddr(o) else CL
    if str(o.get("ref","")).split(".")[0].startswith(("C_HS_","C_BULK_DDR","C_RETURN_DDR")): need=max(need,0.2)
    gs.append(o["geom"].buffer(need+0.15,4))
  gs+=[g.buffer(CL+0.15,4) for (n,l,g) in extra if n!=net]
  u=unary_union(gs); shapely.prepare(u)
  return shapely.contains_xy(u,XX,YY)|shapely.intersects_xy(u,XX,YY)
def route(net,starts,extra,goal_y=float(os.environ.get("GOAL_Y",-10.3))):
  B={L:blocked(net,LAY[L],extra) for L in USE}
  VB=viamask(net,extra)
  ny,nx=XX.shape
  def idx(x,y): return int(round((y-Y0)/H)),int(round((x-X0)/H))
  pq=[];seen={};prev={}
  SR=0.1  # a trace may start anywhere inside the via/ball land (land radius >= 0.15)
  st=set()
  for (L,x,y) in starts:
    j0,i0=idx(x,y); r=int(SR/H)
    for dj in range(-r,r+1):
      for di in range(-r,r+1):
        if (dj*H)**2+(di*H)**2<=SR**2+1e-12:
          j,i=j0+dj,i0+di
          if not B[L][j,i]: k=(L,j,i); st.add(k); seen[k]=0; heapq.heappush(pq,(0,k))
  D8=[(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]
  while pq:
    c,k=heapq.heappop(pq)
    if c>seen.get(k,1e9): continue
    L,j,i=k; y=ys[j]; x=xs[i]
    if y<=goal_y and viaok(net,x,y,extra):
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
      if not(0<=jj<ny and 0<=ii<nx): continue
      if B[L][jj,ii]: continue
      nk=(L,jj,ii); nc=c+(1.414 if dj and di else 1)
      if nc<seen.get(nk,1e9): seen[nk]=nc; prev[nk]=k; heapq.heappush(pq,(nc,nk))
  return None
def topts(path):
  runs=[];cur=None
  for L,j,i in path:
    p=(round(float(xs[i]),4),round(float(ys[j]),4))
    if cur is None or cur[0]!=L: cur=[L,[p]]; runs.append(cur)
    else: cur[1].append(p)
  return runs
def simplify(pts):
  out=[pts[0]]
  for a,b in zip(pts[1:],pts[2:]):
    p=out[-1]; d1=(a[0]-p[0],a[1]-p[1]); d2=(b[0]-a[0],b[1]-a[1])
    if abs(d1[0]*d2[1]-d1[1]*d2[0])>1e-9: out.append(a)
  out.append(pts[-1]); return out
NETVIA={"SYSBOOT6":(0.2,-7.05),"SYSBOOT7":(1.0,-7.05),"SYSBOOT10":(0.2,-7.85)}
def starts_of(net):
  if net in NETVIA: x,y=NETVIA[net]; return [(L,x,y) for L in USE]
  if net=="LCD_VSYNC": return [(0,1.8,-7.85)]
  VB={"LCD_PCLK":(1.8,-8.65),"HDMI_I2C_SDA":(2.6,-8.65),"HDMI_I2C_SCL":(3.4,-8.65),"HDMI_RST_N":(4.2,-8.65)}
  if net in VB: return [(0,)+VB[net]]
order=sys.argv[1].split(",") if len(sys.argv)>1 else ["LCD_VSYNC","SYSBOOT10","SYSBOOT6","SYSBOOT7"]
extra=[];res={};EXITS=[]
for net in order:
  p=route(net,starts_of(net),extra)
  if p is None: print("FAIL",net); res[net]=None; continue
  runs=topts(p); L,(j,i)=p[-1][0],p[-1][1:]
  mids=[(round(float(xs[b[2]]),4),round(float(ys[b[1]]),4)) for a,b in zip(p,p[1:]) if a[0]!=b[0]]
  ex=(round(float(xs[i]),4),round(float(ys[j]),4))
  segs=[]
  for L,pts in runs:
    pts=simplify(pts)
    if len(pts)>=2: segs.append((LAY[L],pts)); extra.append((net,LAY[L],LineString(pts).buffer(W/2)))
  extra.append((net,"all",Point(ex).buffer(0.15))); EXITS.append(ex)
  for m in mids: extra.append((net,"all",Point(m).buffer(0.15)))
  res[net]=dict(segs=segs,exit=ex,vias=mids); print(net,"exit",ex,[(l,len(p)) for l,p in segs])
json.dump(res,open(os.environ.get("OUT","pocket.json"),"w"))
