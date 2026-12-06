import sys, os, json
sys.path.insert(0, '.')
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import route, grid as GR
from shapely.geometry import box
D = route.edited_cache() if False else None
route.CIRCUIT='../../../../../base.circuit.json'
D = route.edited_cache(); f = route.fixed_objs()
W = (-24.6, -19.9, 6.6, -3.6)
G = GR.Grid(*W, D["holes"], (-27.5, -20.0, 27.5, 20.0))
win = box(W[0]-1, W[1]-1, W[2]+1, W[3]+1)
for o in D["objs"]:
    if not o["geom"].intersects(win): continue
    G.add(o["geom"], o["net"], [route.L[x] for x in o["layers"]], ddr=o["ddr"], pour=o["kind"]=="pour", carve=o["kind"]=="pour" and not o["ddr"], kind=o["kind"])
for o in D["lands"] + f: G.add(o["geom"], o["net"], [route.L[x] for x in o["layers"]], kind=o["kind"])
G.build(widths=(0.1, 0.15, 0.2))
net = sys.argv[1]; x0, x1, y0, y1 = map(float, sys.argv[2:6])
tb, vb = G.own_mask(net, 0.1)
fig, axs = plt.subplots(1, 4, figsize=(28, 8))
for ax, (title, m) in zip(axs, [("top", tb[0] > 0), ("inner3", tb[3] > 0), ("bottom", tb[5] > 0), ("via", vb > 0)]):
    ax.imshow(m, origin='lower', extent=(G.x0, G.x0 + G.nx * GR.P, G.y0, G.y0 + G.ny * GR.P), cmap='Greys', vmin=0, vmax=1.5)
    ax.imshow(np.ma.masked_where(G.carve[{"top":0,"inner3":3,"bottom":5}.get(title,0)] <= 0, G.carve[0]), origin='lower', extent=(G.x0, G.x0 + G.nx * GR.P, G.y0, G.y0 + G.ny * GR.P), cmap='autumn', alpha=0.25)
    ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_title(title); ax.grid(True, lw=0.3)
fig.tight_layout(); fig.savefig('/tmp/claude-0/-home-user-pixel-dash/8ccaf2de-efad-5268-845b-44b8c46ecc6a/scratchpad/maps/dbg.png', dpi=80)
# flood fill reachable cells from a land (all signal layers, vias allowed where free)
from collections import deque
lands = {o["ref"]: o for o in D["lands"]}
def reach(ref):
    o = lands.get(ref) or next(q for q in D["objs"] if q["kind"]=="pad" and q["ref"]==ref)
    j0,i0,m = G._cells(o["geom"].buffer(-0.02),0.0)
    seen = np.zeros((6,G.ny,G.nx),bool); q=deque()
    for (j,i) in np.argwhere(m):
        for l in o["layers"]:
            L=route.L[l]; seen[L,j0+j,i0+i]=True; q.append((L,j0+j,i0+i))
    while q:
        l,j,i=q.popleft()
        for dj,di in ((0,1),(0,-1),(1,0),(-1,0)):
            jj,ii=j+dj,i+di
            if 0<=jj<G.ny and 0<=ii<G.nx and not seen[l,jj,ii] and tb[l,jj,ii]<=0:
                seen[l,jj,ii]=True; q.append((l,jj,ii))
        if vb[j,i]<=0:
            for l2 in GR.SIG:
                if not seen[l2,j,i] and tb[l2,j,i]<=0: seen[l2,j,i]=True; q.append((l2,j,i))
    return seen
s1=reach(sys.argv[6]); s2=reach(sys.argv[7])
print('overlap', (s1&s2).any(), 'cells', s1.sum(), s2.sum())
fig,axs=plt.subplots(1,3,figsize=(24,8))
for ax,l in zip(axs,(0,3,5)):
    img=np.zeros((G.ny,G.nx)); img[tb[l]>0]=0.3; img[s1[l]]=0.7; img[s2[l]]=1.0
    ax.imshow(img,origin='lower',extent=(G.x0,G.x0+G.nx*GR.P,G.y0,G.y0+G.ny*GR.P),cmap='viridis'); ax.set_xlim(x0,x1); ax.set_ylim(y0,y1); ax.grid(True,lw=.3)
fig.tight_layout(); fig.savefig('/tmp/claude-0/-home-user-pixel-dash/8ccaf2de-efad-5268-845b-44b8c46ecc6a/scratchpad/maps/reach.png',dpi=80)
