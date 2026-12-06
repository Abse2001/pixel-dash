import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapely.geometry import box
from shapely.strtree import STRtree
def components(objs, net):
    """union-find over the net's copper: touching on a shared layer (vias span all layers)"""
    os_ = [o for o in objs if o['net'] == net]
    par = list(range(len(os_)))
    def f(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    tree = STRtree([o['geom'] for o in os_])
    for i, o in enumerate(os_):
        for j in tree.query(o['geom'].buffer(1e-3)):
            j = int(j)
            if j <= i: continue
            if set(o['layers']) & set(os_[j]['layers']) and o['geom'].distance(os_[j]['geom']) < 1e-3:
                par[f(i)] = f(j)
    groups = {}
    for i in range(len(os_)): groups.setdefault(f(i), []).append(os_[i])
    return sorted(groups.values(), key=len, reverse=True)
