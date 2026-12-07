# culprit2.py copper.json NET[,NET..] : per net, smallest set of other-net new copper (by routed index) whose removal
# from the pour cut-back makes the net one piece again; prints DROP candidates and the pours involved
import json,os,sys
sys.path.insert(0,os.getcwd())
import route as R
from repair import pieces
from carve import carve, CLEAR
from model import carvable_pour, LAY
from shapely.geometry import Point, LineString, box
R.CIRCUIT=os.path.join(R.HERE,"../../../../index.circuit.json")
D=R.edited_cache()
cu=json.load(open(sys.argv[1]))
new=[]
for k,c in enumerate(cu["fixed"]+cu["routed"]):
    idx=k-len(cu["fixed"])
    if c["kind"]=="via": new.append(dict(geom=Point(c["x"],c["y"]).buffer(0.15,16),net=c["net"],layers=list(LAY),kind="via",new=True,idx=idx))
    else: new.append(dict(geom=LineString(c["pts"]).buffer(c["w"]/2,8),net=c["net"],layers=[c["layer"]],kind="trace",new=True,idx=idx))
lands=[dict(o,new=True) for o in D["lands"]]
out={}
for net in sys.argv[2].split(","):
    mine=[o for o in D["objs"] if o["net"]==net]
    pours=[o for o in mine if o["kind"]=="pour" and carvable_pour(o["net"],o["geom"].area,o.get("ddr"),o["geom"],o["layers"][0])]
    others=[o for o in mine if o not in pours]+[n for n in new+lands if n["net"]==net]
    hits={}
    for P in pours:
        b=P["geom"].buffer(CLEAR+0.01)
        hits[id(P)]=[n for n in new+lands if P["layers"][0] in n["layers"] and n["net"]!=net and n["geom"].intersects(b)]
    def npieces(excl):
        cut=[]
        for P in pours:
            hs=[h for h in hits[id(P)] if id(h) not in excl]
            cut+=carve([P],hs) if hs else [P]
        return len(pieces(others+cut,net))
    base=len(pieces(others+pours,net)); cur=npieces(set())
    cand=[h for P in pours for h in hits[id(P)]]
    S=set()
    print(net,"pieces",base,"->",cur,"candidates",len(cand),flush=True)
    while cur>base:
        best=None
        for h in cand:
            if id(h) in S: continue
            v=npieces(S|{id(h)})
            if best is None or v<best[0]: best=(v,h)
        if best[0]>=cur and len(S)>12: break
        S.add(id(best[1])); cur=best[0]
        h=best[1]; print("   ",h["net"],h["kind"],h["layers"][0] if h["kind"]=="trace" else "",h.get("idx"),[round(c,2) for c in h["geom"].centroid.coords[0]],"->",cur,flush=True)
