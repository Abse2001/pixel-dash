# Negotiated-congestion routing of the HDMI connections (PathFinder, as cm4-module/pb/route.ts): the frozen board and
# the hand-placed copper are hard obstacles; the new routes may overlap each other at a price that rises every round
# (present cost) plus the history of each cell, until no two nets share space. Output: hdmi/copper.json.
import json, math, os, sys, time
import numpy as np
from shapely.geometry import Point, LineString, box
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import route as R
import grid as GR
from comps import components
from design import check_lands

LAY = GR.LAY


def setup(circuit):
    R.CIRCUIT = circuit
    D = R.edited_cache()
    fobjs = R.fixed_objs()
    bad = [b for b in check_lands(D, fobjs) if not (b[5] == "pour")]
    if bad:
        print("fixed copper conflicts:"); [print("  ", b) for b in bad[:40]]
    from parts import OUTLINE
    from shapely.geometry import Polygon
    W = (-24.6, -30.8, 6.6, -3.6)
    G = GR.Grid(W[0], W[1], W[2], W[3], D["holes"], (-27.5, -20.0, 27.5, 20.0))
    G.outline = Polygon(OUTLINE)
    win = box(W[0] - 1, W[1] - 1, W[2] + 1, W[3] + 1)
    for o in D["objs"]:
        if not o["geom"].intersects(win): continue
        G.add(o["geom"], o["net"], [R.L[x] for x in o["layers"]], ddr=o["ddr"], pour=o["kind"] == "pour", carve=o["kind"] == "pour" and not o["ddr"], kind=o["kind"])
    for o in D["lands"] + fobjs:
        G.add(o["geom"], o["net"], [R.L[x] for x in o["layers"]], kind=o["kind"])
    G.build(widths=(0.1, 0.15, 0.2))
    sec = json.load(open(os.path.join(os.path.dirname(R.HERE), "frozen-inputs/protected-secondary.json")))
    for w in sec["windows"]:
        a, b = (w["a"]["x"] + 50.2, w["a"]["y"] - 17.0), (w["b"]["x"] + 50.2, w["b"]["y"] - 17.0)
        g = LineString([a, b]) if a != b else Point(a)
        c = G._cells(g, w["radius"] / math.cos(math.pi / 16) + 0.275)
        if c: j0, i0, m = c; G.vb[j0:j0 + m.shape[0], i0:i0 + m.shape[1]][m] += 1000
    return D, G, fobjs


_SC, _OM = {}, {}
def static_comps(net):
    if net not in _SC:
        _SC[net] = [dict(objs=c, area=sum(o["geom"].area for o in c)) for c in components([o for o in _G.objs if o["net"] == net], net)]
    return _SC[net]


def obj_masks(o):
    k = id(o)
    if k not in _OM:
        c = _G._cells(o["geom"], 0.0)
        if c is None: _OM[k] = None; return None
        if o["kind"] == "pour":
            inner = _G._cells(o["geom"].buffer(-0.03), 0.0)
        else:
            inner = c
        _OM[k] = (c, inner)
    return _OM[k]


def merge_groups(groups, extra):
    """static groups of a net joined by routed copper of the net"""
    gs = [dict(objs=list(g["objs"]), area=g["area"]) for g in groups]
    for o in extra:
        hit = [g for g in gs if any(set(o["layers"]) & set(q["layers"]) and o["geom"].distance(q["geom"]) < 1e-3 for q in g["objs"] if q["geom"].bounds[0] <= o["geom"].bounds[2] + 0.01 and q["geom"].bounds[2] >= o["geom"].bounds[0] - 0.01 and q["geom"].bounds[1] <= o["geom"].bounds[3] + 0.01 and q["geom"].bounds[3] >= o["geom"].bounds[1] - 0.01)]
        new = dict(objs=[o], area=o["geom"].area)
        for g in hit:
            new["objs"] += g["objs"]; new["area"] += g["area"]; gs.remove(g)
        gs.append(new)
    return gs


class Dyn:
    """stamps of the routed copper: total and per net, per trace width and for vias"""
    def __init__(self, G):
        self.G = G
        self.T = {w: np.zeros((6, G.ny, G.nx), np.int16) for w in G.widths}
        self.V = np.zeros((G.ny, G.nx), np.int16)
        self.netT, self.netV = {}, {}

    def stamp(self, obj, sgn):
        G = self.G
        net = obj["net"]
        if net not in self.netT:
            self.netT[net] = {w: np.zeros((6, G.ny, G.nx), np.int8) for w in G.widths}
            self.netV[net] = np.zeros((G.ny, G.nx), np.int8)
        if "masks" not in obj:
            ms = []
            for l in obj["layers"]:
                for w in G.widths:
                    c = G._cells(obj["geom"], GR.GAP + w / 2)
                    if c: ms.append((w, l) + c)
            c = G._cells(obj["geom"], GR.GAP + GR.VIA_D / 2)
            if c: ms.append(("v", None) + c)
            obj["masks"] = ms
        for (w, l, j0, i0, m) in obj["masks"]:
            sl = (slice(j0, j0 + m.shape[0]), slice(i0, i0 + m.shape[1]))
            if w == "v":
                self.V[sl][m] += sgn; self.netV[net][sl][m] += sgn
            else:
                self.T[w][l][sl][m] += sgn; self.netT[net][w][l][sl][m] += sgn

    def other(self, net, w):
        t = self.T[w].astype(np.float32); v = self.V.astype(np.float32)
        if net in self.netT:
            t -= self.netT[net][w]; v -= self.netV[net]
        return t, v


def negotiate(circuit, iters=40, only=None):
    global _G
    D, G, fobjs = setup(circuit)
    _G = G
    lands = {o["ref"]: o for o in D["lands"]}
    find = lambda ref: lands.get(ref) or next(q for q in D["objs"] if q["kind"] == "pad" and q["ref"] == ref)
    tl = R.tasks()
    if only: tl = [x for x in tl if x[0] in only]
    dyn = Dyn(G)
    hist_t = np.zeros((6, G.ny, G.nx), np.float32); hist_v = np.zeros((G.ny, G.nx), np.float32)
    own = {}
    routes = [None] * len(tl)   # list of copper objs
    paths = [None] * len(tl)
    def cells(refs):
        st = []
        for _, ref in refs:
            o = find(ref)
            c = G._cells(o["geom"].buffer(-0.02) if o["geom"].area > 0.01 else o["geom"], 0.0)
            j0, i0, m = c
            for (j, i) in np.argwhere(m):
                for l in o["layers"]: st.append((R.L[l], j0 + j, i0 + i))
        return st
    for it in range(iters):
        pres = 0.6 * (1.6 ** it)
        t0 = time.time(); fails = []; joined = 0
        for k, (net, w, starts, goal) in enumerate(tl):
            wk = min(G.widths, key=lambda v: abs(v - w))
            if routes[k] is not None:
                # keep a route that conflicts with nobody
                ot, ov = dyn.other(net, wk) if paths[k] else (None, None)
                if paths[k] and not any(ot[l, j, i] > 0 for (l, j, i) in paths[k]) and not any(ov[j, i] > 0 for (j, i) in paths[k + 0 and 0 or k] and [] or []):
                    vias_ok = all(ov[j, i] <= 0 for (j, i) in route_vias(paths[k]))
                    if vias_ok: continue
                for o in routes[k]: dyn.stamp(o, -1)
                routes[k] = None; paths[k] = None
            st = cells(starts)
            # goal
            gm = np.zeros((6, G.ny, G.nx), bool); gv = np.zeros((G.ny, G.nx), bool)
            if goal == "net":
                comps_static = static_comps(net)
                dyn_objs = [o for kk, r in enumerate(routes) if r and kk != k and tl[kk][0] == net for o in r]
                groups = merge_groups(comps_static, dyn_objs)
                sg = [find(r) for _, r in starts]
                main = max(groups, key=lambda g: g["area"])
                touch = lambda o: any(o["geom"].distance(s["geom"]) < 1e-3 and set(o["layers"]) & set(R.L[x] for x in s["layers"]) for s in sg)
                if any(touch(o) for o in main["objs"]):
                    joined += 1; routes[k] = []; paths[k] = []; continue
                for o in main["objs"]:
                    mk = obj_masks(o)
                    if mk is None: continue
                    (j0, i0, m), inner = mk
                    for l in o["layers"]:
                        if l in GR.SIG: gm[l, j0:j0 + m.shape[0], i0:i0 + m.shape[1]] |= m
                    if inner is not None:
                        jj, ii, mm = inner; gv[jj:jj + mm.shape[0], ii:ii + mm.shape[1]] |= mm
            else:
                for l, j, i in cells(goal): gm[l, j, i] = True
            key = (net, wk)
            if key not in own: own[key] = G.own_mask(net, wk)
            tb, vb = own[key]
            ot, ov = dyn.other(net, wk)
            cost_t = pres * ot + hist_t; cost_v = pres * ov * 2 + hist_v
            path = GR.astar_cost(G, net, wk, st, gm, gv, tb, vb, cost_t, cost_v)
            if path is None:
                fails.append(k); continue
            runs, vias = GR.path_to_copper(G, path, wk)
            objs = []
            for l, pts in runs:
                if len(pts) >= 2:
                    objs.append(dict(geom=LineString(pts).buffer(wk / 2, 8), net=net, layers=[l], kind="trace", pts=pts, w=wk))
            for (x, y) in vias:
                objs.append(dict(geom=Point(x, y).buffer(0.15, 16), net=net, layers=list(range(6)), kind="via", xy=(x, y)))
            for o in objs: dyn.stamp(o, +1)
            routes[k] = objs; paths[k] = [(l, j, i) for (l, j, i) in path]
        # conflicts
        nconf = 0
        for k, (net, w, _, _) in enumerate(tl):
            if not paths[k]: continue
            wk = min(G.widths, key=lambda v: abs(v - w))
            ot, ov = dyn.other(net, wk)
            bad = [(l, j, i) for (l, j, i) in paths[k] if ot[l, j, i] > 0] + [(None, j, i) for (j, i) in route_vias(paths[k]) if ov[j, i] > 0]
            if bad:
                nconf += 1
                for (l, j, i) in bad:
                    if l is None: hist_v[j, i] += 0.5
                    else: hist_t[l, j, i] += 0.3
        print(f"round {it}: {nconf} conflicting, {len(fails)} failed, {joined} already joined, {time.time()-t0:.0f}s", flush=True)
        if nconf == 0 and not fails:
            break
    out = []
    for k, r in enumerate(routes):
        for o in r or []:
            if o["kind"] == "trace":
                out.append(dict(kind="trace", net=o["net"], layer=LAY[o["layers"][0]], pts=[(round(x, 4), round(y, 4)) for x, y in o["pts"]], w=o["w"]))
            else:
                out.append(dict(kind="via", net=o["net"], x=round(o["xy"][0], 4), y=round(o["xy"][1], 4)))
    failed = [tl[k][0] + ":" + tl[k][2][0][1] for k in fails]
    json.dump(dict(fixed=R.FIXED, routed=out, fails=failed), open(R.HERE + "/copper.json", "w"), indent=0)
    print("failed:", failed)
    return D, G, out, failed


def route_vias(path):
    return [(j, i) for (a, b) in zip(path, path[1:]) for (l, j, i) in [b] if a[0] != b[0]]


if __name__ == "__main__":
    negotiate(sys.argv[1], only=set(sys.argv[2].split(",")) if len(sys.argv) > 2 else None)
