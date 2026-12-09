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
CLEANUP = 4
TOUCH = 0.045  # goal cells: within (trace half width - margin) of the goal copper


CARVE_MIN_AREA = 15.0  # mm2: planes and the wide inner3 rails (VDD_3V3, GPIO_IO) may be cut back; narrow strips are connections (verify.py proves no split)


def carvable(o):
    from model import carvable_pour
    if o["kind"] != "pour": return False
    if os.environ.get("REPAIR") and o["geom"].area < float(os.environ.get("REPAIR_CARVE_MIN", 40)):
        return False  # repair routes cross only planes: cutting another strip would split that one
    if os.environ.get("CARVE_MIN") and o["geom"].area < float(os.environ["CARVE_MIN"]):
        return False  # hand finish: thin published strips stay whole
    return carvable_pour(o["net"], o["geom"].area, o["ddr"], o["geom"], o["layers"][0])


# nets with no published copper: the land every connection of the net joins
ANCHOR = {"HDMI_1V2": "U_HDMI_1V2.pin1", "HDMI_REXT": "R_HDMI_REXT.pin1"}


def setup(circuit):
    R.CIRCUIT = circuit
    D = R.edited_cache()
    fobjs = R.fixed_objs()
    if os.environ.get("REPAIR"):
        # repair mode: pours cut back from the kept copper as apply.py will write them; cut-off pieces as starts
        from shapely.geometry import shape
        from carve import carve
        from repair import new_copper
        D["objs"] = carve(D["objs"], new_copper(json.load(open(os.environ["KEEP_COPPER"])), D))
        rp = json.load(open(os.environ["REPAIR"]))
        for l in rp["lands"]:
            D["lands"].append(dict(geom=shape(l["geom"]), net=l["net"], layers=l["layers"], kind=l["kind"], ref=l["ref"], ddr=False, new=True))
    bad = [b for b in check_lands(D, fobjs) if not (b[5] == "pour")]
    if bad:
        print("fixed copper conflicts:"); [print("  ", b) for b in bad[:40]]
    from parts import OUTLINE
    from shapely.geometry import Polygon
    W = tuple(json.loads(os.environ["GRID_WIN"])) if os.environ.get("GRID_WIN") else (-24.6, -30.8, 6.6, -3.6)
    G = GR.Grid(W[0], W[1], W[2], W[3], D["holes"], (-27.5, -20.0, 27.5, 20.0))
    G.outline = Polygon(OUTLINE)
    win = box(W[0] - 1, W[1] - 1, W[2] + 1, W[3] + 1)
    for o in D["objs"]:
        if not o["geom"].intersects(win): continue
        g = G.add(o["geom"], o["net"], [R.L[x] for x in o["layers"]], ddr=o["ddr"], pour=o["kind"] == "pour", carve=carvable(o), kind=o["kind"], gap=o.get("gap"))
        g["new"] = bool(o.get("new"))
    for o in D["lands"] + fobjs:
        g = G.add(o["geom"], o["net"], [R.L[x] for x in o["layers"]], kind=o["kind"], gap=o.get("gap"))
        g["new"] = True
    G.build(widths=(0.1, 0.15, 0.2))
    # reference copper within 0.4 mm (plan view) of a DDR trace is never cut back: inside that zone the carve-able
    # pours are hard obstacles (carve.py / apply.py leave them as published)
    from model import ddr_keep_zone
    zone = ddr_keep_zone(D["objs"])
    for o in D["objs"]:
        if o["kind"] == "pour" and carvable(o) and o["geom"].intersects(win) and o["geom"].intersects(zone):
            part = o["geom"].intersection(zone)
            if not part.is_empty and part.area > 1e-5:
                for w in G.widths:
                    c = G._cells(part, GR.GAP + w / 2)
                    if c:
                        j0, i0, m = c
                        for L in o["layers"]: G.tb[w][R.L[L], j0:j0 + m.shape[0], i0:i0 + m.shape[1]][m] += 1
                c = G._cells(part, GR.VGAP + GR.VIA_D / 2)
                if c:
                    j0, i0, m = c; G.vb[j0:j0 + m.shape[0], i0:i0 + m.shape[1]][m] += 1
    sec = json.load(open(os.path.join(os.path.dirname(R.HERE), "frozen-inputs/protected-secondary.json")))
    for w in sec["windows"]:
        a, b = (w["a"]["x"] + 50.2, w["a"]["y"] - 17.0), (w["b"]["x"] + 50.2, w["b"]["y"] - 17.0)
        g = LineString([a, b]) if a != b else Point(a)
        c = G._cells(g, w["radius"] / math.cos(math.pi / 16) + 0.275)
        if c: j0, i0, m = c; G.vb[j0:j0 + m.shape[0], i0:i0 + m.shape[1]][m] += 1000
        # the window's reference copper on its layer stays as published: no new trace within the pour cut-back of it
        from shapely.geometry import Polygon as _Poly
        poly = _Poly([(q["x"] + 50.2, q["y"] - 17.0) for q in w["polygon"]]).intersection(box(w["box"][0] + 50.2, w["box"][1] - 17.0, w["box"][2] + 50.2, w["box"][3] - 17.0))
        for wd in G.widths:
            c = G._cells(poly, 0.14 + GR.GAP + wd / 2)
            if c: j0, i0, m = c; G.tb[wd][R.L[w["layer"]], j0:j0 + m.shape[0], i0:i0 + m.shape[1]][m] += 1000
    return D, G, fobjs


_SC, _OM = {}, {}
def static_comps(net):
    if net not in _SC:
        _SC[net] = [dict(objs=c, area=sum(o["geom"].area for o in c)) for c in components([o for o in _G.objs if o["net"] == net], net)]
    return _SC[net]


def anchor_comp(net, comps, find):
    """one object of the net's anchor: its largest component with published copper, else the ANCHOR land"""
    pub = [c for c in comps if any(not o.get("new") for o in c["objs"])]
    if pub:
        return next(o for o in max(pub, key=lambda c: c["area"])["objs"])
    land = find(ANCHOR[net])
    return min((o for c in comps for o in c["objs"]), key=lambda o: o["geom"].distance(land["geom"]) + (0 if o["geom"].intersects(land["geom"]) else 1))


def obj_masks(o):
    k = id(o)
    if k not in _OM:
        c = _G._cells(o["geom"], TOUCH)  # a trace centre within half a width of the copper touches it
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
            gap = GR.VGAP if obj["kind"] == "via" else GR.GAP
            for l in obj["layers"]:
                for w in G.widths:
                    c = G._cells(obj["geom"], gap + w / 2)
                    if c: ms.append((w, l) + c)
            c = G._cells(obj["geom"], GR.VGAP + GR.VIA_D / 2)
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


def negotiate(circuit, iters=int(os.environ.get("ITERS", 40)), only=None):
    global _G
    D, G, fobjs = setup(circuit)
    _G = G
    # incremental repair: copper of an earlier run kept as fixed obstacles/net copper, except the listed pieces
    keep = os.environ.get("KEEP_COPPER")
    if keep:
        prev = json.load(open(keep))
        drop = json.loads(os.environ.get("DROP", "[]"))  # [[net, index-in-routed or -1 for the whole net], ...]
        dropnets = {d[0] for d in drop if d[1] == -1}; dropidx = {d[1] for d in drop if d[1] >= 0}
        kept = [c for k, c in enumerate(prev["routed"]) if c["net"] not in dropnets and k not in dropidx]
        for c in kept:
            if c["kind"] == "via":
                g = Point(c["x"], c["y"]).buffer(0.15, 16); ls = list(range(6))
            else:
                g = LineString(c["pts"]).buffer(c["w"] / 2, 8); ls = [LAY.index(c["layer"])]
            G.add_live(g, c["net"], ls, kind=c["kind"])["new"] = True  # routed copper, not the net's published anchor
        G._kept = kept
    lands = {o["ref"]: o for o in D["lands"]}
    lands.update({o["ref"]: o for o in fobjs if o.get("ref", "fixed") != "fixed"})
    find = lambda ref: lands.get(ref) or next(q for q in D["objs"] if q["kind"] == "pad" and q["ref"] == ref)
    tl = R.tasks()
    if only: tl = [x for x in tl if x[0] in only]
    if os.environ.get("ONLY_TASKS"):  # hand finish: just these connections ("NET:start-ref")
        want = set(json.loads(os.environ["ONLY_TASKS"]))
        tl = [x for x in tl if x[0] + ":" + x[2][0][1] in want]
    if os.environ.get("REPAIR"):
        tl = [(net, w, [("land", r) for r in (ref if isinstance(ref, list) else [ref])], "net") for net, w, ref in json.load(open(os.environ["REPAIR"]))["tasks"]]
    if os.environ.get("SEED"):
        import random; random.Random(int(os.environ["SEED"])).shuffle(tl)
    dyn = Dyn(G)
    hist_t = np.zeros((6, G.ny, G.nx), np.float32); hist_v = np.zeros((G.ny, G.nx), np.float32)
    own = {}
    routes = [None] * len(tl)   # list of copper objs
    paths = [None] * len(tl)
    def cells(refs, grow=0.0):
        st = []
        for _, ref in refs:
            o = find(ref)
            c = G._cells(o["geom"] if grow else (o["geom"].buffer(-0.02) if o["geom"].area > 0.01 else o["geom"]), grow)
            j0, i0, m = c
            for (j, i) in np.argwhere(m):
                for l in o["layers"]: st.append((R.L[l], j0 + j, i0 + i))
        return st
    for it in range(iters):
        pres = 0.6 * (1.6 ** it) if it < iters - CLEANUP else 1e5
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
                anchor = anchor_comp(net, comps_static, find)
                main = next(g for g in groups if any(o is anchor for o in g["objs"]))
                touch = lambda o: any(o["geom"].distance(s["geom"]) < 1e-3 and set(o["layers"]) & set(R.L[x] for x in s["layers"]) for s in sg)
                if any(touch(o) for o in main["objs"]):
                    joined += 1; routes[k] = []; paths[k] = []; continue
                goal_objs = main["objs"]
                if os.environ.get("REPAIR"):
                    # repair: bridge to any other piece of the net (the cuts are short; pieces chain up to the main one)
                    goal_objs = [o for g in groups if not any(touch(q) for q in g["objs"]) for o in g["objs"]]
                for o in goal_objs:
                    mk = obj_masks(o)
                    if mk is None: continue
                    (j0, i0, m), inner = mk
                    GL = (0, 1, 3, 4, 5) if (os.environ.get("REPAIR") or os.environ.get("PLANE_ROUTE")) else GR.SIG
                    for l in o["layers"]:
                        if l in GL: gm[l, j0:j0 + m.shape[0], i0:i0 + m.shape[1]] |= m  # goal on every routed layer
                    if inner is not None:
                        jj, ii, mm = inner; gv[jj:jj + mm.shape[0], ii:ii + mm.shape[1]] |= mm
            else:
                for l, j, i in cells(goal, TOUCH): gm[l, j, i] = True
            key = (net, wk)
            if key not in own: own[key] = G.own_mask(net, wk)
            tb, vb = own[key]
            ot, ov = dyn.other(net, wk)
            cost_t = pres * ot + hist_t; cost_v = pres * ov * 2 + hist_v
            if os.environ.get("DEBUG_TASK") == net: print("DBG", net, wk, len(st), int(gm.sum()), int(gv.sum()), [int(gm[l].sum()) for l in range(6)], len(goal_objs) if goal == "net" else -1, flush=True)
            path = GR.astar_cost(G, net, wk, st, gm, gv, tb, vb, cost_t, cost_v, layers=[0, 1, 3, 4, 5] if (os.environ.get("REPAIR") or os.environ.get("PLANE_ROUTE")) else GR.SIG)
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
        nconf = 0; conf_names = []
        for k, (net, w, _, _) in enumerate(tl):
            if not paths[k]: continue
            wk = min(G.widths, key=lambda v: abs(v - w))
            ot, ov = dyn.other(net, wk)
            bad = [(l, j, i) for (l, j, i) in paths[k] if ot[l, j, i] > 0] + [(None, j, i) for (j, i) in route_vias(paths[k]) if ov[j, i] > 0]
            if bad:
                nconf += 1; conf_names.append(net + ":" + tl[k][2][0][1])
                for (l, j, i) in bad:
                    if l is None: hist_v[j, i] += 0.5
                    else: hist_t[l, j, i] += 0.3
        # a "net" connection is done only if it still reaches the net's anchor through the final routes of this round
        # (a route it landed on may have been ripped up since): otherwise rip it up for the next round
        lost = []
        for k, (net, w, starts, goal) in enumerate(tl):
            if goal != "net" or routes[k] is None: continue
            comps_static = static_comps(net)
            dyn_objs = [o for kk, r in enumerate(routes) if r and tl[kk][0] == net for o in r]
            groups = merge_groups(comps_static, dyn_objs)
            anchor = anchor_comp(net, comps_static, find)
            main = next(g for g in groups if any(o is anchor for o in g["objs"]))
            sg = [find(r) for _, r in starts]
            mo = main["objs"]
            if not any(o["geom"].distance(s["geom"]) < 1e-3 and set(o["layers"]) & set(R.L[x] for x in s["layers"]) for s in sg for o in mo):
                lost.append(k)
        for k in lost:
            for o in routes[k]: dyn.stamp(o, -1)
            routes[k] = None; paths[k] = None; fails.append(k)
        print(f"round {it}: {nconf} conflicting, {len(fails)} failed, {joined} already joined, {len(lost)} lost, {time.time()-t0:.0f}s", flush=True)
        if fails: print("   failed now:", [tl[k][0] + ":" + tl[k][2][0][1] for k in fails], flush=True)
        if os.environ.get("COPPER_SNAP"):  # this round's routes and which of them conflict (for a hand finish)
            snap = []
            for kk, r in enumerate(routes):
                for o in r or []:
                    d = dict(kind="trace", net=o["net"], layer=LAY[o["layers"][0]], pts=[(round(x, 4), round(y, 4)) for x, y in o["pts"]], w=o["w"]) if o["kind"] == "trace" else dict(kind="via", net=o["net"], x=round(o["xy"][0], 4), y=round(o["xy"][1], 4))
                    d["task"] = kk; snap.append(d)
            bad_tasks = [kk for kk, (net, w, _, _) in enumerate(tl) if paths[kk] and (net + ":" + tl[kk][2][0][1]) in conf_names]
            json.dump(dict(fixed=R.FIXED, routed=(getattr(G, "_kept", None) or []) + snap, round=it, conflicts=conf_names, bad_tasks=bad_tasks,
                           tasks=[[t[0], t[2][0][1]] for t in tl]), open(os.environ["COPPER_SNAP"], "w"))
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
    print("conflicting:", conf_names)
    if getattr(G, "_kept", None) is not None: out = G._kept + out
    json.dump(dict(fixed=R.FIXED, routed=out, fails=failed, conflicts=conf_names), open(os.environ.get("COPPER_OUT", R.HERE + "/copper.json"), "w"), indent=0)
    print("failed:", failed)
    return D, G, out, failed


def route_vias(path):
    return [(j, i) for (a, b) in zip(path, path[1:]) for (l, j, i) in [b] if a[0] != b[0]]


if __name__ == "__main__":
    negotiate(sys.argv[1], only=set(sys.argv[2].split(",")) if len(sys.argv) > 2 else None)
