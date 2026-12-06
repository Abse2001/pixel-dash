import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MP
from shapely.geometry import box
from design import *
def draw(D, out, win, layers=("top","inner3","bottom"), extra=()):
    x0,x1,y0,y1=win; W=box(x0,y0,x1,y1)
    fig,axs=plt.subplots(1,len(layers),figsize=(9*len(layers),9*(y1-y0)/(x1-x0)+1))
    if len(layers)==1: axs=[axs]
    def poly(ax,g,fc,ec='none',a=0.8,z=1):
        if g.is_empty: return
        for p in getattr(g,'geoms',[g]):
            if p.geom_type!='Polygon': continue
            ax.add_patch(MP(list(p.exterior.coords),closed=True,fc=fc,ec=ec,alpha=a,zorder=z,lw=0.3))
            for h in p.interiors: ax.add_patch(MP(list(h.coords),closed=True,fc='white',ec='none',zorder=z))
    for ax,L in zip(axs,layers):
        ax.set_xlim(x0,x1); ax.set_ylim(y0,y1); ax.set_aspect('equal'); ax.set_title(L); ax.grid(True,lw=0.3)
        for o in D['objs']:
            if L not in o['layers'] or not o['geom'].intersects(W): continue
            c={'pour':'#f0e0b0','trace':'#444','via':'#2a2','pad':'#a050a0'}[o['kind']]
            if o['ddr']: c='#e04040' if o['kind']!='pour' else '#f0a0a0'
            poly(ax,o['geom'].intersection(W),c,z={'pour':1,'trace':3,'via':4,'pad':2}[o['kind']])
        for o in list(D['lands'])+list(extra):
            if L in o['layers'] and o['geom'].intersects(W):
                poly(ax,o['geom'],'#2060ff' if o['kind']=='pad' else ('#00a0a0' if o['kind']!='via' else '#ff8000'),z=5)
                if o['kind']=='pad' and o['ref'].endswith(('pin1','pin2')) and not o['ref'].startswith('U_HDMI.'):
                    c=o['geom'].centroid; ax.text(c.x,c.y,o['ref'].split('.')[0].replace('C_HDMI_','').replace('R_HDMI_',''),fontsize=5,zorder=9)
    fig.tight_layout(); fig.savefig(out,dpi=100)
if __name__=='__main__':
    D=edited(sys.argv[1]); win=tuple(map(float,sys.argv[3:7])); draw(D,sys.argv[2],win)
