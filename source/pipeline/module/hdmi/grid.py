# Local grid router for the HDMI additions (board coordinates, +y north, 0.05 mm grid).
# Clearance stamps as in cm4-module/pb/route.ts: a trace centre may not come within (gap + half width) of other-net
# copper, a via centre within (gap + via radius). DDR-net copper uses the 0.5 mm spacing of the measured freeze rule
# instead of the 0.1 mm copper rule, on every layer it occupies, and a new via keeps that 0.5 mm on all layers.
# Signal layers: top, inner3, bottom. inner1/inner4 (ground) and inner2 (VDDS_DDR) carry no new traces: a new via only
# cuts an antipad there. Non-DDR pours on the signal layers may be crossed at a price; they are carved afterwards.
import heapq, math, os
import numpy as np
import shapely
from shapely.geometry import Point, LineString, box, Polygon

LAY = ["top", "inner1", "inner2", "inner3", "inner4", "bottom"]
SIG = [0, 3, 5]
P = 0.05
GAP = 0.09 + 0.002  # trace / pad spacing: JLCPCB multilayer 0.09 mm (BGA fan-outs)
VGAP = 0.1 + 0.012  # anything to a via pad: 0.1 mm, which keeps the 0.2 mm via-hole-to-copper rule
DDR_GAP = 0.5 + 0.012
DDR_VIA_GAP = 0.3 + 0.012
VIA_D, VIA_H = 0.3, 0.1
EDGE = 0.3


class Grid:
    def __init__(self, x0, y0, x1, y1, holes, board):
        self.x0, self.y0 = x0, y0
        self.nx = int(round((x1 - x0) / P)) + 1
        self.ny = int(round((y1 - y0) / P)) + 1
        xs = x0 + np.arange(self.nx) * P
        ys = y0 + np.arange(self.ny) * P
        self.X, self.Y = np.meshgrid(xs, ys)  # [ny, nx]
        self.objs = []  # dict(net, layers, geom, ddr, pour, carve)
        self.board = board  # (bx0, by0, bx1, by1)
        self.holes = holes  # [(x, y, r)]

    def ij(self, x, y):
        return int(round((y - self.y0) / P)), int(round((x - self.x0) / P))

    def xy(self, j, i):
        return self.x0 + i * P, self.y0 + j * P

    def add(self, geom, net, layers, ddr=False, pour=False, carve=False, kind="", gap=None):
        self.objs.append(dict(geom=geom, net=net, layers=list(layers), ddr=ddr, pour=pour, carve=carve, kind=kind, gap=gap))
        return self.objs[-1]

    # ---------- stamps ----------
    def _cells(self, geom, reach):
        if geom.is_empty:
            return None
        b = geom.bounds
        i0 = max(0, int(math.floor((b[0] - reach - self.x0) / P)) - 1); i1 = min(self.nx - 1, int(math.ceil((b[2] + reach - self.x0) / P)) + 1)
        j0 = max(0, int(math.floor((b[1] - reach - self.y0) / P)) - 1); j1 = min(self.ny - 1, int(math.ceil((b[3] + reach - self.y0) / P)) + 1)
        if i1 < i0 or j1 < j0:
            return None
        X = self.X[j0:j1 + 1, i0:i1 + 1]; Y = self.Y[j0:j1 + 1, i0:i1 + 1]
        g = geom.buffer(reach - 1e-4, 16) if reach > 0 else geom
        m = shapely.contains_xy(g, X, Y) | shapely.intersects_xy(g, X, Y)
        return (j0, i0, m)

    def build(self, widths=(0.1, 0.2, 0.3)):
        """block[w][layer]: count of other-copper stamps that forbid a trace centre of width w; vblock: via centres.
        cost[layer]: extra price on carve-able pours. own[net] lists the stamps per net so a net ignores its own."""
        self.widths = widths
        L = len(LAY)
        self.tb = {w: np.zeros((L, self.ny, self.nx), np.int32) for w in widths}
        self.vb = np.zeros((self.ny, self.nx), np.int32)
        self.carve = np.zeros((L, self.ny, self.nx), np.float32)
        self.stamps = []  # (obj index, w or 'v', layer, j0, i0, mask)
        for k, o in enumerate(self.objs):
            self._stamp(k, o, +1)
        # board edge (outline polygon) and mounting holes
        if getattr(self, "outline", None) is not None:
            ring = self.outline.exterior
            pts = shapely.points(self.X, self.Y)
            de = shapely.distance(ring, pts)
            de = np.where(shapely.contains(self.outline, pts), de, -de)
        else:
            bx0, by0, bx1, by1 = self.board
            de = np.minimum.reduce([self.X - bx0, bx1 - self.X, self.Y - by0, by1 - self.Y])
        for (hx, hy, hr) in self.holes:
            de = np.minimum(de, np.hypot(self.X - hx, self.Y - hy) - hr)
        for w in widths:
            self.tb[w][:, de < EDGE + w / 2] += 1000
        self.vb[de < EDGE + VIA_D / 2] += 1000
        # traces only on the signal layers (repair routes may also use the plane layers, carving the planes)
        import os as _os
        for w in widths:
            for l in range(L):
                if l not in SIG and not (_os.environ.get("REPAIR") or (_os.environ.get("PLANE_ROUTE") and l in (1, 4))):
                    self.tb[w][l] += 1000

    def _stamp(self, k, o, sgn):
        g = o["geom"]
        gap = DDR_GAP if o["ddr"] else (o.get("gap") or (VGAP if o.get("kind") == "via" else GAP))
        for l in o["layers"]:
            for w in self.widths:
                c = self._cells(g, gap + w / 2)
                if c is None:
                    continue
                j0, i0, m = c
                if o["carve"]:
                    self.carve[l, j0:j0 + m.shape[0], i0:i0 + m.shape[1]][m] += sgn * (1 if w == self.widths[0] else 0)
                else:
                    self.tb[w][l, j0:j0 + m.shape[0], i0:i0 + m.shape[1]][m] += sgn
                if sgn > 0:
                    self.stamps.append((k, w, l, j0, i0, m))
        # a via of another net may not come within the gap of any copper (carve-able pours too, unless on a plane layer
        # where the antipad is cut): via stamp on all layers of the object
        if o["carve"] and o["pour"]:
            return
        # a new via may come to 0.3 mm of DDR copper (measured freeze rule; crosstalk in si/lcd_si.py), traces 0.5 mm
        vgap = (DDR_VIA_GAP if o["ddr"] else max(gap, VGAP))
        c = self._cells(g, vgap + VIA_D / 2)
        if c is not None:
            j0, i0, m = c
            self.vb[j0:j0 + m.shape[0], i0:i0 + m.shape[1]][m] += sgn
            if sgn > 0:
                self.stamps.append((k, "v", None, j0, i0, m))

    def add_live(self, geom, net, layers, kind=""):
        o = self.add(geom, net, layers, kind=kind)
        self._stamp(len(self.objs) - 1, o, +1)
        return o

    def own_mask(self, net, w):
        """cells blocked only by the net's own copper are free for it: subtract its own stamps"""
        tb = self.tb[w].copy(); vb = self.vb.copy()
        for (k, ww, l, j0, i0, m) in self.stamps:
            if self.objs[k]["net"] != net or self.objs[k]["carve"]:
                continue
            if ww == "v":
                vb[j0:j0 + m.shape[0], i0:i0 + m.shape[1]][m] -= 1
            elif ww == w:
                tb[l, j0:j0 + m.shape[0], i0:i0 + m.shape[1]][m] -= 1
        return tb, vb

    def goal_cells(self, net, plane_layers=(1, 2, 4)):
        """cells inside the net's existing copper: per signal layer (trace may end there) and via cells (a via there
        lands on the net's pour on a plane layer, or on its copper on any layer)"""
        L = len(LAY)
        g = np.zeros((L, self.ny, self.nx), bool)
        gv = np.zeros((self.ny, self.nx), bool)
        for o in self.objs:
            if o["net"] != net:
                continue
            c = self._cells(o["geom"], 0.0)
            if c is None:
                continue
            j0, i0, m = c
            if o["pour"]:
                inner = self._cells(o["geom"].buffer(-0.2), 0.0)
                if inner is not None:
                    jj, ii, mm = inner
                    gv[jj:jj + mm.shape[0], ii:ii + mm.shape[1]] |= mm
            for l in o["layers"]:
                g[l, j0:j0 + m.shape[0], i0:i0 + m.shape[1]] |= m
                if l in SIG or o["kind"] == "via":
                    gv[j0:j0 + m.shape[0], i0:i0 + m.shape[1]] |= m
        return g, gv


def astar(G, net, w, starts, goal, goalv, via_cost=1.2, allow_via=True, carve_cost=3.0, layers=SIG, extra_block=None,
          max_exp=3_000_000, bias=None):
    """starts: list of (l, j, i); returns list of (l, j, i) from start to goal (layer change = via at that cell)"""
    tb, vb = G.own_mask(net, w)
    ny, nx = G.ny, G.nx
    INF = 1e18
    dist = {}
    heap = []
    goal_any = np.argwhere(goal.any(axis=0) | goalv)
    if len(goal_any) == 0:
        return None
    gj, gi = goal_any[:, 0], goal_any[:, 1]

    def h(j, i):
        d = np.min(np.maximum(np.abs(gj - j), np.abs(gi - i)) + 0.414 * np.minimum(np.abs(gj - j), np.abs(gi - i)))
        return d * P

    hcache = {}
    def H(j, i):
        key = (j >> 2, i >> 2)
        v = hcache.get(key)
        if v is None:
            v = max(0.0, h(j, i) - 0.3)
            hcache[key] = v
        return v

    par = {}
    for s in starts:
        dist[s] = 0.0
        heapq.heappush(heap, (H(s[1], s[2]), 0.0, s))
        par[s] = None
    N8 = [(0, 1, 1.0), (0, -1, 1.0), (1, 0, 1.0), (-1, 0, 1.0), (1, 1, 1.4142), (1, -1, 1.4142), (-1, 1, 1.4142), (-1, -1, 1.4142)]
    exp = 0
    while heap:
        f, d, s = heapq.heappop(heap)
        if d > dist.get(s, INF):
            continue
        l, j, i = s
        if goal[l, j, i] or (goalv[j, i] and par[s] is not None and par[s][0] != l):
            path = []
            while s is not None:
                path.append(s); s = par[s]
            return path[::-1]
        exp += 1
        if exp > max_exp:
            return None
        for dj, di, c in N8:
            jj, ii = j + dj, i + di
            if jj < 0 or ii < 0 or jj >= ny or ii >= nx:
                continue
            if tb[l, jj, ii] > 0 or (extra_block is not None and extra_block[l, jj, ii]):
                continue
            if dj and di and (tb[l, j, ii] > 0 or tb[l, jj, i] > 0):
                continue
            nd = d + c * P + carve_cost * P * (G.carve[l, jj, ii] > 0)
            if bias is not None:
                nd += bias[l, jj, ii] * P
            t = (l, jj, ii)
            if nd < dist.get(t, INF):
                dist[t] = nd; par[t] = s
                heapq.heappush(heap, (nd + H(jj, ii), nd, t))
        if allow_via and vb[j, i] <= 0:
            for l2 in layers:
                if l2 == l:
                    continue
                if tb[l2, j, i] > 0 and not goalv[j, i]:
                    continue
                nd = d + via_cost
                t = (l2, j, i)
                if goalv[j, i]:
                    if nd < dist.get(t, INF):
                        dist[t] = nd; par[t] = s
                        # landing on the pour: done
                        path = [t]; q = s
                        while q is not None:
                            path.append(q); q = par[q]
                        return path[::-1]
                if nd < dist.get(t, INF):
                    dist[t] = nd; par[t] = s
                    heapq.heappush(heap, (nd + H(j, i), nd, t))
    return None


def path_to_copper(G, path, w):
    """grid path -> [(layer, [(x,y),...])] runs and via points"""
    runs, vias = [], []
    cur = None
    for k, (l, j, i) in enumerate(path):
        x, y = G.xy(j, i)
        if cur is None or cur[0] != l:
            if cur is not None:
                vias.append((x, y))
            cur = [l, [(x, y)]]
            runs.append(cur)
        else:
            cur[1].append((x, y))
    out = []
    for l, pts in runs:
        out.append((l, simplify(pts)))
    return out, vias


def simplify(pts):
    if len(pts) <= 2:
        return pts
    out = [pts[0]]
    for k in range(1, len(pts) - 1):
        a, b, c = out[-1], pts[k], pts[k + 1]
        d1 = (round((b[0] - a[0]) / P), round((b[1] - a[1]) / P)); d2 = (round((c[0] - b[0]) / P), round((c[1] - b[1]) / P))
        n1 = (np.sign(d1[0]), np.sign(d1[1])); n2 = (np.sign(d2[0]), np.sign(d2[1]))
        if n1 != n2:
            out.append(b)
    out.append(pts[-1])
    return out


def astar_cost(G, net, w, starts, goal, goalv, tb, vb, cost_t, cost_v, via_cost=1.0, carve_cost=3.0, layers=SIG, max_exp=int(os.environ.get("MAX_EXP", 4_000_000))):
    """A* with hard blocks (tb, vb: >0 blocked) and soft prices (cost_t[l], cost_v: extra mm per cell / per via)"""
    ny, nx = G.ny, G.nx
    INF = 1e18
    goal_any = np.argwhere(goal.any(axis=0) | goalv)
    if len(goal_any) == 0:
        return None
    gj, gi = goal_any[:, 0], goal_any[:, 1]
    hcache = {}
    def H(j, i):
        key = (j >> 2, i >> 2)
        v = hcache.get(key)
        if v is None:
            d = np.min(np.maximum(np.abs(gj - j), np.abs(gi - i)) + 0.414 * np.minimum(np.abs(gj - j), np.abs(gi - i)))
            v = max(0.0, d * P - 0.3); hcache[key] = v
        return v
    dist, par, heap = {}, {}, []
    starts = [s for s in starts if s[0] in layers]
    for s in starts:
        dist[s] = 0.0; par[s] = None
        heapq.heappush(heap, (H(s[1], s[2]), 0.0, s))
    N8 = [(0, 1, 1.0), (0, -1, 1.0), (1, 0, 1.0), (-1, 0, 1.0), (1, 1, 1.4142), (1, -1, 1.4142), (-1, 1, 1.4142), (-1, -1, 1.4142)]
    carve = G.carve
    exp = 0
    while heap:
        f, d, s = heapq.heappop(heap)
        if d > dist.get(s, INF):
            continue
        l, j, i = s
        if goal[l, j, i]:
            path = []
            while s is not None: path.append(s); s = par[s]
            return path[::-1]
        exp += 1
        if exp > max_exp:
            return None
        tl, cl = tb[l], cost_t[l]
        for dj, di, c in N8:
            jj, ii = j + dj, i + di
            if jj < 0 or ii < 0 or jj >= ny or ii >= nx or tl[jj, ii] > 0:
                continue
            if dj and di and (tl[j, ii] > 0 or tl[jj, i] > 0):
                continue
            nd = d + c * P * (1.0 + cl[jj, ii]) + (carve_cost * P if carve[l, jj, ii] > 0 else 0.0)
            t = (l, jj, ii)
            if nd < dist.get(t, INF):
                dist[t] = nd; par[t] = s
                heapq.heappush(heap, (nd + H(jj, ii), nd, t))
        if vb[j, i] <= 0:
            vc = via_cost + cost_v[j, i]
            if goalv[j, i]:
                t = ("via-goal", j, i)
                nd = d + vc
                path = [s]; q = par[s]
                while q is not None: path.append(q); q = par[q]
                path = path[::-1]
                # mark the landing via: repeat the cell on another layer
                l2 = next((x for x in layers if x != l), l)
                return path + [(l2, j, i)]
            for l2 in layers:
                if l2 == l or tb[l2, j, i] > 0:
                    continue
                nd = d + vc
                t = (l2, j, i)
                if nd < dist.get(t, INF):
                    dist[t] = nd; par[t] = s
                    heapq.heappush(heap, (nd + H(j, i), nd, t))
    return None
