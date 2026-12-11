import sys,os,json,pickle,glob; sys.path.insert(0,os.getcwd())
import route as R
from repair import new_copper
from shapely.geometry import box
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
R.CIRCUIT='../../../../index.circuit.json'
D=R.edited_cache(); cu=json.load(open(sys.argv[1])); pk=sys.argv[2]; cx,cy,h=map(float,sys.argv[3:6]); out=sys.argv[6]; hl=sys.argv[7].split(",") if len(sys.argv)>7 else []
allc=pickle.load(open(pk,"rb"))+new_copper(cu,D); win=box(cx-h,cy-h,cx+h,cy+h)
LAYS=["top","inner1","inner3","inner4","bottom"]; fig,axs=plt.subplots(1,5,figsize=(50,10.5))
import zlib
def col(n):
    if n in hl: return ["red","blue","lime","magenta"][hl.index(n)%4]
    if n.startswith("DDR"): return "orange"
    if n=="GND": return "#bbbbbb"
    return plt.cm.tab20(zlib.crc32(n.encode())%20)
for ax,L in zip(axs,LAYS):
    for o in allc:
        if L not in o["layers"] or not o["geom"].intersects(win): continue
        g=o["geom"].intersection(win)
        for p in getattr(g,"geoms",[g]):
            if p.geom_type!="Polygon": continue
            a=0.35 if o["kind"]=="pour" else 0.9
            ax.fill(*p.exterior.xy,color=col(o["net"]),alpha=a,ec="k" if o["kind"]!="pour" else None,lw=0.3)
            for i in p.interiors: ax.fill(*i.xy,color="white")
            if p.area>0.02 or o["kind"]!="pour":
                c=p.representative_point(); ax.text(c.x,c.y,(o.get("ref") or o["net"])[:14]+("" if o.get("ref") is None else "\n"+o["net"][:12]),fontsize=5,ha="center",va="center")
    ax.set_xlim(cx-h,cx+h); ax.set_ylim(cy-h,cy+h); ax.set_aspect("equal"); ax.set_title(L); ax.grid(lw=0.2)
plt.tight_layout(); plt.savefig(out,dpi=70)
