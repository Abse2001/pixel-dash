import sys,os,json; sys.path.insert(0,os.getcwd())
import route as R
from repair import new_copper
from shapely.ops import unary_union
R.CIRCUIT='../../../../index.circuit.json'
D=R.edited_cache(); cu=json.load(open(sys.argv[1])); PN=sys.argv[2] if len(sys.argv)>2 else "VDDS_DDR"
new=new_copper(cu,D)
plane=unary_union([o["geom"] for o in D["objs"] if o["kind"]=="pour" and o["layers"]==["inner2"] and o["net"]==PN])
oth=[o for o in new if "inner2" in o["layers"] and o["net"]!=PN]
tr=[o for o in oth if o["kind"]=="trace"]
def n(objs):
    g=plane.difference(unary_union([o["geom"].buffer(0.13) for o in objs]))
    return sorted([round(p.area,2) for p in getattr(g,"geoms",[g]) if p.area>0.05],reverse=True)
print("published pieces",sorted([round(p.area,2) for p in getattr(plane,"geoms",[plane])],reverse=True)[:8])
print("vias only",n([o for o in oth if o["kind"]!="trace"])[:10])
print("all",n(oth)[:12])
for t in tr:
    c=t["_c"] if "_c" in t else None
    print(t["net"],[round(v,2) for v in t["geom"].bounds],"without it:",n([o for o in oth if o is not t])[:10])
