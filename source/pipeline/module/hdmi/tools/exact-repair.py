# exact-geometry repair of nets split by the pour cut-back: each cut-off piece is joined to another piece of its net
# on a 0.025 mm grid; all other copper (pours already cut back as apply.py writes them) is an obstacle, except planes
# (carvable pours >= REPAIR_CARVE_MIN outside the DDR keep zone), which the new trace may cross.
import sys,json,os,heapq,math; sys.path.insert(0,os.getcwd())
import numpy as np, shapely
import route as R
from model import BYPASS_GAP, BYPASS_PARTS, CX, CY, MOD, carvable_pour, ddr_keep_zone, LAY
from parts import MOVED, OUTLINE
from carve import carve
from repair import new_copper, pieces
from shapely.geometry import Point, LineString, Polygon, box
from shapely.ops import unary_union
R.CIRCUIT='../../../../index.circuit.json'
D=R.edited_cache()
cu=json.load(open(sys.argv[1])); OUT=sys.argv[2]; ONLY=set(sys.argv[3].split(",")) if len(sys.argv)>3 else None
USE=[int(x) for x in os.environ.get("USE","0,1,3,4,5").split(",")]; LC={2:float(os.environ.get("L2COST",3))}; H=0.025; CL=0.104; MINA=float(os.environ.get("REPAIR_CARVE_MIN",40)); PAD=float(os.environ.get("PADWIN",5))
edge_x, edge_y = zip(*OUTLINE)
edge_margin = 0.3
RW = box(min(edge_x) + edge_margin, min(edge_y) + edge_margin,
         max(edge_x) - edge_margin, max(edge_y) - edge_margin)
Z=ddr_keep_zone(D["objs"])
with open(os.path.join(MOD, "frozen-inputs/protected-secondary.json")) as f:
    windows = json.load(f)["windows"]
reference_zones = {
    layer: unary_union([
        Polygon([(p["x"] - CX, p["y"] - CY) for p in w["polygon"]])
        for w in windows if w["layer"] == layer
    ]) for layer in LAY
}
protected_pours = {layer: [] for layer in LAY}
for obj in D["objs"]:
    if obj["kind"] == "pour":
        layer = obj["layers"][0]
        region = reference_zones[layer]
        if obj["geom"].intersects(region):
            protected_pours[layer].append((obj["net"], obj["geom"].intersection(region)))
drill_keepout = unary_union([
    LineString([(w[k]["x"] - CX, w[k]["y"] - CY) for k in ("a", "b")])
    .buffer(w["radius"] / math.cos(math.pi / 16) + 0.276, 32)
    for w in windows
])
# Match the mounting-hole copper clearance and via drill separation in check.ts.
mounting_via_keepout = unary_union([
    Point(x, y).buffer(radius + 0.651, 32) for x, y, radius in D["holes"]
])
# The measured release check uses planner land polygons, which can extend
# beyond the rendered pads used for connectivity. Moved lands come from D.
bypass_lands = {layer: [] for layer in LAY}
with open(os.path.join(MOD, "local-carrier-pending.json")) as f:
    planner_items = json.load(f)["model"]["items"]
for pad in planner_items:
    ref = pad.get("ref") or ""
    if pad.get("kind") != "pad" or not ref.startswith(BYPASS_PARTS) or ref.split(".")[0] in MOVED:
        continue
    points = [(p["x"] - CX, p["y"] - CY) for p in pad["pts"]]
    shape = Polygon(points) if len(points) > 2 else Point(points[0]).buffer(pad["r"])
    bypass_lands[pad["layers"][0]].append((pad["net"], shape))
for pad in D["lands"]:
    if (pad.get("ref") or "").startswith(BYPASS_PARTS):
        bypass_lands[pad["layers"][0]].append((pad["net"], pad["geom"]))
POWER=("GND","VDD","VIN","CM4_1V8","CM4_3V3","PMIC","GPIO_IO","HDMI_1V2","VDDS")
isddr=lambda o: o.get("ddr") or o["net"].startswith("DDR_")
new=new_copper(cu,D)
import pickle,hashlib
_ck=os.path.join(os.environ.get("XCACHE","/tmp"),"cut_"+hashlib.sha1(json.dumps([cu["fixed"],cu["routed"]],sort_keys=True).encode()).hexdigest()[:12]+".pkl")
if os.path.exists(_ck): cut=pickle.load(open(_ck,"rb"))
else: cut=carve(D["objs"],new); pickle.dump(cut,open(_ck,"wb"))
NF=len(cu['fixed']); NR=len(cu['routed'])
for _c,_o in zip(cu['routed'],new[NF:NF+NR]): _o['_c']=_c
live=new[NF:NF+NR]
allc=cut+new[:NF]+new[NF+NR:]
# a fragment of a plane stays a plane: after the cut-back the pieces of a plane are judged by the published pour's
# area, not by their own (a sliver of the ground plane is not a connection strip)
from shapely.strtree import STRtree
_pl=[o for o in D["objs"] if o["kind"]=="pour" and not isddr(o) and o["geom"].area>=MINA and carvable_pour(o["net"],o["geom"].area,o.get("ddr"),o["geom"],o["layers"][0])]
_pt=STRtree([o["geom"] for o in _pl])
_plane_buffers=[o["geom"].buffer(1e-6) for o in _pl]
for o in cut:
  if o["kind"]!="pour" or o["geom"].is_empty: continue
  rp=o["geom"].representative_point()
  o["plane"]=any(_pl[int(i)]["net"]==o["net"] and _pl[int(i)]["layers"]==o["layers"] and _plane_buffers[int(i)].contains(rp) for i in _pt.query(rp))
# floating islands (pour pieces touching no pad, via or trace of their net) connect nothing: a trace may cross them
_nb=[o for o in allc+live if o["kind"]!="pour"]; _nt=STRtree([o["geom"] for o in _nb])
_fl=0
for o in cut:
  if o["kind"]!="pour" or o.get("plane") or isddr(o) or o["geom"].is_empty: continue
  L0=o["layers"][0]
  nearby = _nt.query(o["geom"], predicate="dwithin", distance=1e-6)
  if not any(_nb[int(i)]["net"]==o["net"] and L0 in _nb[int(i)]["layers"] and _nb[int(i)]["geom"].distance(o["geom"])<1e-6 for i in nearby):
    o["plane"]=True; o["floating"]=True; _fl+=1
print("floating islands",_fl,flush=True)
print("plane fragments",sum(1 for o in cut if o.get("plane")),"strip pours",sum(1 for o in cut if o["kind"]=="pour" and not o.get("plane")),flush=True)
BAN2=set()
# inner2 carries the supply planes: a repair may slot a plane there but must never split one
P2={}
for _o in D["objs"]:
  if _o["kind"]=="pour" and _o["layers"]==["inner2"] and _o["geom"].area>=MINA: P2.setdefault(_o["net"],[]).append(_o["geom"])
P2={n:unary_union(g) for n,g in P2.items()}
def p2count(extra=()):
  out={}
  for n,pl in P2.items():
    v=[o["geom"] for o in new[:NF]+new[NF+NR:]+live if "inner2" in o["layers"] and o["net"]!=n and o.get("new",True)]+[g for nn,g in extra if nn!=n]
    v=[g for g in v if g.intersects(pl)]
    g=pl.difference(unary_union([x.buffer(0.13) for x in v])) if v else pl
    out[n]=sum(1 for p in getattr(g,"geoms",[g]) if p.area>1.0)
  return out
def splits(net,runs,W):
  ex=[]
  for a,b in zip(runs,runs[1:]): ex.append((net,Point(b[1][0]).buffer(0.15,16)))
  for L,pts in runs:
    if L==2 and len(pts)>1: ex.append((net,LineString(pts).buffer(W/2,8)))
  if not ex: return set()
  c0=p2count(); c1=p2count(ex)
  return {n for n in c0 if c1[n]>c0[n]}
def obst(o):
  if o.get("floating"): return None
  if o["kind"]=="pour" and o["layers"]==["inner2"] and (o["net"] in BAN2 or o["net"].startswith("DDR_")): return o["geom"]   # inner2 carries the supply planes: never cut one
  if o["kind"]=="pour" and o.get("plane"):
    g=o["geom"].intersection(Z); return None if (g.is_empty or g.area<1e-6) else g
  return o["geom"]
def vneed(o):
  # Leave margin for polygon approximations and coordinate round-tripping.
  return max(0.303 if isddr(o) else CL, BYPASS_GAP + .003 if o.get("gap") else CL)
def tneed(o):
  return max(0.503 if isddr(o) else CL, BYPASS_GAP + .003 if o.get("gap") else CL)
def simplify(pts):
  out=[pts[0]]
  for a,b in zip(pts[1:],pts[2:]):
    p=out[-1]; d1=(a[0]-p[0],a[1]-p[1]); d2=(b[0]-a[0],b[1]-a[1])
    if abs(d1[0]*d2[1]-d1[1]*d2[0])>1e-9: out.append(a)
  out.append(pts[-1]); return out
added=[]; failed=[]; LAST={}
DEPTH=int(os.environ.get("DEPTH",2))
MAX_EXP=int(os.environ.get("MAX_EXP",0))

def save_partial():
  partial=OUT+".part"
  temporary=partial+".tmp"
  with open(temporary,"w") as f:
    json.dump(dict(cu,routed=[o["_c"] for o in live],conflicts=[],fails=list(failed)),f)
  os.replace(temporary,partial)

def join(net,src,others,W):
  LAST.pop("hits", None)
  for pad in (PAD,2*PAD,4*PAD):
    r=join1(net,src,others,W,pad)
    if r!="nogoal": return r
  return None
def join1(net,src,others,W,PAD):
  b=unary_union([o["geom"] for o in src]).intersection(RW).bounds
  x0, y0, x1, y1 = RW.bounds
  X0,Y0,X1,Y1=max(b[0]-PAD,x0),max(b[1]-PAD,y0),min(b[2]+PAD,x1),min(b[3]+PAD,y1)
  win=box(X0,Y0,X1,Y1)
  xs=np.arange(X0,X1+1e-9,H); ys=np.arange(Y0,Y1+1e-9,H); XX,YY=np.meshgrid(xs,ys); ny,nx=XX.shape
  def mask(gs):
    gs=[g for g in gs if g is not None and not g.is_empty]
    if not gs: return np.zeros(XX.shape,bool)
    u=unary_union(gs); shapely.prepare(u); return shapely.contains_xy(u,XX,YY)|shapely.intersects_xy(u,XX,YY)
  # Rasterize obstacles just outside the window too: their clearance
  # envelopes can reach the grid even when their copper does not.
  padded_win = win.buffer(0.7 + W / 2)
  near=[o for o in allc+live if o["geom"].intersects(padded_win)]
  oth=[(o,obst(o)) for o in near if o["net"]!=net]; oth=[(o,g) for o,g in oth if g is not None]
  own=[o for o in near if o["net"]==net]
  B={}
  protected = {
      layer: [geom for other_net, geom in pours if other_net != net and geom.intersects(padded_win)]
      for layer, pours in protected_pours.items()
  }
  bypass = {
      layer: [geom for other_net, geom in lands if other_net != net and geom.intersects(padded_win)]
      for layer, lands in bypass_lands.items()
  }
  for L in USE:
    blk=mask([g.buffer(tneed(o)+W/2,16) for o,g in oth if LAY[L] in o["layers"]])
    inside=mask([o["geom"].buffer(-W/2-0.005) for o in own if LAY[L] in o["layers"] and o["kind"]!="via"])
    B[L]=(blk&~inside)|mask([g.buffer(0.132 + W/2, 16) for g in protected[LAY[L]]]
                           + [g.buffer(BYPASS_GAP + W/2, 16) for g in bypass[LAY[L]]])
  via_spacing = [o["geom"].buffer(0.251, 16) for o in near if o["kind"] == "via"]
  VB=mask([g.buffer(vneed(o)+0.15,16) for o,g in oth]
          + [g.buffer(0.282, 16) for pours in protected.values() for g in pours]
          + [g.buffer(BYPASS_GAP + .15, 16) for lands in bypass.values() for g in lands]
          + via_spacing + [drill_keepout, mounting_via_keepout])
  S={L:mask([o["geom"].buffer(-0.02) for o in src if LAY[L] in o["layers"]])&~B[L] for L in USE}
  G={L:mask([o["geom"].buffer(-0.02) for c in others for o in c if LAY[L] in o["layers"]]) for L in USE}
  if not any(G[L].any() for L in USE): return "nogoal"
  from scipy.ndimage import distance_transform_edt
  Gany=np.zeros(XX.shape,bool)
  for L in USE: Gany|=G[L]
  HH=distance_transform_edt(~Gany)*0.999
  pq=[];seen={};prev={};closed=set()
  for L in USE:
    for j,i in zip(*np.nonzero(S[L])): k=(L,int(j),int(i)); seen[k]=0; pq.append((float(HH[j,i]),k))
  heapq.heapify(pq)
  D8=[(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]
  while pq:
    _,k=heapq.heappop(pq)
    c=seen[k]
    if k in closed: continue
    closed.add(k)
    L,j,i=k
    if G[L][j,i]:
      path=[k]
      while path[-1] in prev: path.append(prev[path[-1]])
      path=path[::-1]; runs=[];cur=None
      for L,j,i in path:
        q=(round(float(xs[i]),4),round(float(ys[j]),4))
        if cur is None or cur[0]!=L: cur=[L,[q]]; runs.append(cur)
        else: cur[1].append(q)
      return runs
    if MAX_EXP and len(closed)>=MAX_EXP:
      break
    if not VB[j,i]:
      for L2 in USE:
        if L2!=L and not B[L2][j,i]:
          nk=(L2,j,i); nc=c+12
          if nc<seen.get(nk,1e9): seen[nk]=nc; prev[nk]=k; heapq.heappush(pq,(nc+float(HH[nk[1],nk[2]]),nk))
    for dj,di in D8:
      jj,ii=j+dj,i+di
      if not(0<=jj<ny and 0<=ii<nx) or B[L][jj,ii]: continue
      nk=(L,jj,ii); nc=c+(1.414 if dj and di else 1)*LC.get(L,1)
      if nc<seen.get(nk,1e9): seen[nk]=nc; prev[nk]=k; heapq.heappush(pq,(nc+float(HH[nk[1],nk[2]]),nk))
  if DEPTH>0 or os.environ.get("XDEBUG"):
    # cheapest way through: blocked cells cost 400 each; name the copper the path has to cross
    pq=[];seen={};prev={};closed=set()
    for L in USE:
      for j,i in zip(*np.nonzero(S[L])): k=(L,int(j),int(i)); seen[k]=0; pq.append((float(HH[j,i]),k))
    heapq.heapify(pq); end=None
    while pq:
      _,k=heapq.heappop(pq)
      c=seen[k]
      if k in closed: continue
      closed.add(k)
      L,j,i=k
      if G[L][j,i]: end=k; break
      if MAX_EXP and len(closed)>=MAX_EXP: break
      for L2 in USE:
        if L2!=L:
          nk=(L2,j,i); nc=c+12+(4000 if VB[j,i] else 0)+(400 if B[L2][j,i] else 0)
          if nc<seen.get(nk,1e9): seen[nk]=nc; prev[nk]=k; heapq.heappush(pq,(nc+float(HH[nk[1],nk[2]]),nk))
      for dj,di in D8:
        jj,ii=j+dj,i+di
        if not(0<=jj<ny and 0<=ii<nx): continue
        nk=(L,jj,ii); nc=c+(1.414 if dj and di else 1)+(400 if B[L][jj,ii] else 0)
        if nc<seen.get(nk,1e9): seen[nk]=nc; prev[nk]=k; heapq.heappush(pq,(nc+float(HH[nk[1],nk[2]]),nk))
    if end:
      path=[end]
      while path[-1] in prev: path.append(prev[path[-1]])
      hits={}
      for (L,j,i),(Lp,jp,ip) in zip(path,path[1:]+[path[-1]]):
        p=Point(float(xs[i]),float(ys[j]))
        if B[L][j,i]:
          for o,g in oth:
            if LAY[L] in o["layers"] and g.distance(p)<tneed(o)+W/2:
              key=(o["net"],o["kind"],LAY[L],round(o["geom"].area,1),"new" if o.get("new") else "pub"); hits.setdefault(key,(round(p.x,2),round(p.y,2)))
        if L!=Lp and VB[j,i]:
          for o,g in oth:
            if g.distance(p)<vneed(o)+0.15:
              key=("VIA>",o["net"],o["kind"],o["layers"][0],round(o["geom"].area,1)); hits.setdefault(key,(round(p.x,2),round(p.y,2)))
      LAST["hits"]=hits
      if os.environ.get("XDEBUG"): print("   W",W,"cost",round(seen[end]),"must cross:",hits,flush=True)
  return None

NORIP=("HDMI0_TX","HDMI0_CLK","DDR_","NC","USB","SD_","OSC")
def connect(net,widths=None):
  """join the pieces of net; returns the list of pieces that stayed apart"""
  comps=[list(c) for c in pieces(allc+live,net) if any(o["geom"].intersects(RW) for o in c)]
  if widths is None: widths=tuple(float(w) for w in os.environ["WIDTHS"].split(",")) if os.environ.get("WIDTHS") else (0.2,0.15,0.1) if net.startswith(POWER) else (0.1,)
  stuck={}
  while len(comps)>1:
    comps.sort(key=lambda c: sum(o["geom"].area for o in c))
    src=next((c for c in comps if id(c) not in stuck),None)
    if src is None: break
    others=[c for c in comps if c is not src]; runs=None
    for W in widths:
      BAN2.clear(); runs=join(net,src,others,W)
      for _ in range(3):
        if not runs: break
        sp=splits(net,runs,W)
        if not sp: break
        print("   path would split",sorted(sp),"on inner2; retry without crossing",flush=True)
        if sp<=BAN2: runs=None; break
        BAN2.update(sp); runs=join(net,src,others,W)
      else: runs=None
      BAN2.clear()
      if runs: break
    desc=sorted({o.get("ref") for o in src if o["kind"]=="pad" and o.get("ref")})[:3]
    if not runs:
      stuck[id(src)]=(desc,dict(LAST.get("hits",{}))); continue
    add=[]
    for a,b in zip(runs,runs[1:]):
      v=dict(kind="via",net=net,x=b[1][0][0],y=b[1][0][1]); add.append(dict(net=net,kind="via",geom=Point(v["x"],v["y"]).buffer(0.15,16),layers=list(LAY),new=True,_c=v))
    for L,pts in runs:
      if len(pts)<2: continue
      pts=simplify(pts); t=dict(kind="trace",net=net,layer=LAY[L],pts=[list(q) for q in pts],w=W)
      add.append(dict(net=net,kind="trace",geom=LineString(pts).buffer(W/2,8),layers=[LAY[L]],new=True,_c=t))
    live.extend(add)
    end=runs[-1]; EP=Point(end[1][-1]); EL=LAY[end[0]]
    dst=next(c for c in others if any(EL in o["layers"] and o["geom"].buffer(0.03).contains(EP) for o in c))
    print("   joined",net,desc,"w",W,[(LAY[L],len(p),round(LineString(p).length,2) if len(p)>1 else 0) for L,p in runs],flush=True)
    stuck.pop(id(dst),None)
    comps=[c for c in comps if c is not src and c is not dst]+[src+dst+add]
    if DEPTH==0:
      save_partial()
  # When every remaining component is stuck, report the joins needed to reach the main piece.
  return list(stuck.values())[:-1] if len(comps)>1 else []
def ripcands(net,bad,hitsonly=False):
  sig={o["net"] for o in live if not o["net"].startswith(POWER+NORIP)}-{net}
  out=[]
  for desc,hits in bad:
    for k in hits:
      n=k[1] if k[0]=="VIA>" else k[0]
      if n in sig and n not in out: out.append(n)
  if hitsonly: return out
  strips=[o for o in D["objs"] if o["net"]==net and o["kind"]=="pour"]
  for o in live:
    if o["net"] in sig and o["net"] not in out and any((o["kind"]=="via" or s_["layers"][0] in o["layers"]) and o["geom"].distance(s_["geom"])<0.14 for s_ in strips): out.append(o["net"])
  return out

def sighits(net,bad):
  sig={o["net"] for o in live if not o["net"].startswith(POWER+NORIP) or o["net"] in os.environ.get("POWERRIP","").split(",")}-{net}
  out=[]
  for desc,hits in bad:
    for k,pos in hits.items():
      n=k[1] if k[0]=="VIA>" else k[0]
      if n in sig: out.append((n,pos))
  return out
def clip(v,pos,Rr):
  """take out the copper of routed net v inside a disc; the rest of the net stays"""
  disc=Point(pos).buffer(Rr,24); keep=[]
  for o in live:
    if o["net"]!=v or not o["geom"].intersects(disc): keep.append(o); continue
    if o["kind"]!="trace": continue
    c=o["_c"]; rest=LineString(c["pts"]).difference(disc)
    for part in getattr(rest,"geoms",[rest]):
      if part.is_empty or part.length<0.05: continue
      pts=[[round(x,4),round(y,4)] for x,y in part.coords]; t=dict(c,pts=pts)
      keep.append(dict(net=v,kind="trace",geom=LineString(pts).buffer(c["w"]/2,8),layers=list(o["layers"]),new=True,_c=t))
  live[:]=keep
RADII=tuple(float(x) for x in os.environ.get("RADII","1.0,2.5").split(","))
def solve(net,depth,widths=None,ind="   "):
  bad=connect(net,widths)
  if not bad: return True
  if depth==0: return False
  for Rr in RADII:
    hs=sighits(net,bad)
    if not hs: print(ind,net,"blocked by fixed copper only",[list(h.items())[:4] for d,h in bad],flush=True); return False
    snap=list(live); vs=[]
    for n,pos in hs:
      clip(n,pos,Rr)
      if n not in vs: vs.append(n)
    print(ind,net,"local rip r",Rr,hs,flush=True)
    b2=connect(net,widths)
    if b2:
      # the way through moved on to other copper: clip that too, once
      hs2=sighits(net,b2)
      for n,pos in hs2:
        clip(n,pos,Rr)
        if n not in vs: vs.append(n)
      if hs2: print(ind,net,"local rip more",hs2,flush=True); b2=connect(net,widths)
    if b2: live[:]=snap; bad=b2 if sighits(net,b2) else bad; continue
    if all(solve(v,depth-1,None if v.startswith(POWER) else (0.1,),ind+"   ") for v in vs): print(ind,net,"joined; re-routed",vs,flush=True); return True
    print(ind,net,"joined but",vs,"not all re-routed",flush=True); live[:]=snap
  return False
_ord=os.environ.get("ORDER","").split(",")
# A newly placed part may introduce a net with two bare lands and no routed copper yet.
route_nets = {o["net"] for o in new} | {o["net"] for o in cut if o["kind"] == "pour"}
for net in sorted(route_nets,key=lambda n:(_ord.index(n) if n in _ord else 99,n)):
  if not net or net.startswith(("DDR_","NC")) or (ONLY and net not in ONLY): continue
  n0=len([c for c in pieces(allc+live,net) if any(o["geom"].intersects(RW) for o in c)])
  if n0<=1: continue
  print(net,n0,"pieces",flush=True)
  snap=list(live)
  if not solve(net,DEPTH):
    if DEPTH>0:
      live[:]=snap; connect(net)
    failed.append(net)
  save_partial()
cu["routed"]=[o["_c"] for o in live]
cu["conflicts"]=[]; cu["fails"]=failed
json.dump(cu,open(OUT,"w")); print("failed",failed)
