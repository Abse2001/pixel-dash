import sys
exec(open('dbg.py').read().split("net = sys.argv[1]")[0])
x,y=float(sys.argv[1]),float(sys.argv[2]); j,i=G.ij(x,y)
print('tb0',G.tb[0.1][0,j,i],'vb',G.vb[j,i])
for (k,w,l,j0,i0,m) in G.stamps:
    if w==0.1 and l==0 and j0<=j<j0+m.shape[0] and i0<=i<i0+m.shape[1] and m[j-j0,i-i0]:
        o=G.objs[k]; print(o['kind'],o['net'],o['ddr'],o['carve'],[round(v,2) for v in o['geom'].bounds])
for yy in [ -8.5-0.05*k for k in range(25)]:
    j,i=G.ij(1.8,yy); print(round(yy,2), G.tb[0.1][0,j,i], [ (G.objs[k]['kind'],G.objs[k]['net']) for (k,w,l,j0,i0,m) in G.stamps if w==0.1 and l==0 and j0<=j<j0+m.shape[0] and i0<=i<i0+m.shape[1] and m[j-j0,i-i0]])
