"""Whole board to 0.15 mm via holes (owner decision: JLCPCB minimum 0.15 / 0.30): every via whose hole wall would come
within 0.20 mm of other-net copper (centre < 0.275 mm from pads, traces, vias on any layer) moves to the nearest legal
spot, with the trace ends attached to it:
  - via centre >= 0.275 mm (+2 um) from other-net pads / traces / vias on every layer;
  - each moved trace segment >= 0.100 mm (+2 um) from other-net copper on its layer;
  - a via inside a land of its own net stays inside that land (via-in-pad);
  - DDR vias move <= 0.05 mm; non-DDR copper never gets closer to DDR copper than it was (when under 0.5 mm);
  - pours of other nets are cut back around the moved via (0.13 mm beyond its pad), DDR pours never.
Reads dist/module.circuit.json (the built board); edits plan.json, pours.json, routes.json and the routed DDR file
(plan coordinates) and writes dist/via-nudge.json (every move). Rebuild afterwards."""
import json, math, sys
from pathlib import Path
from shapely.geometry import Point, LineString, Polygon
from shapely.strtree import STRtree
from shapely.ops import unary_union

M = Path(__file__).resolve().parent
sys.path.insert(0, str(M / "hdmi"))
from model import rendered_pads, pad_nets

HOLE_R, PAD_R, NEED_V, NEED_T, EPS = 0.075, 0.15, 0.275, 0.100, 0.002


def main():
    cj = json.loads((M / "dist/module.circuit.json").read_text())
    plan = json.loads((M / "plan.json").read_text()); routes = json.loads((M / "routes.json").read_text())
    pours = json.loads((M / "pours.json").read_text())
    ddrp = M / "ddr/ddr-cpu-ram.routed.json"; ddr = json.loads(ddrp.read_text())
    E = plan["edge"]; CX, CY = (E["x0"] + E["x1"]) / 2, (E["y0"] + E["y1"]) / 2
    isddr = lambda n: bool(n) and n.startswith("DDR_")
    # copper of the built board (rendered coordinates)
    objs = []  # dict(kind, net, layers, geom, seg=(a,b,w) for traces)
    pn = pad_nets(plan, routes)
    for ref, label, layer, g in rendered_pads(cj):
        objs.append(dict(kind="pad", net=pn.get(f"{ref}.{label}") or f"NC:{ref}.{label}", layers={layer}, geom=g))
    for e in cj:
        if e["type"] == "pcb_trace":
            r = e["route"]
            for a, b in zip(r, r[1:]):
                if a.get("route_type") == "wire" and b.get("route_type") == "wire" and a["layer"] == b["layer"]:
                    pa, pb = (a["x"], a["y"]), (b["x"], b["y"])
                    g = (LineString([pa, pb]) if pa != pb else Point(pa)).buffer(a["width"] / 2, 8)
                    objs.append(dict(kind="trace", net=e.get("net_name"), layers={a["layer"]}, geom=g, seg=(pa, pb, a["width"])))
        elif e["type"] == "pcb_via":
            objs.append(dict(kind="via", net=e.get("net_name"), layers={"top", "inner1", "inner2", "inner3", "inner4", "bottom"},
                             geom=Point(e["x"], e["y"]).buffer(PAD_R, 16), xy=(e["x"], e["y"])))
    tree = STRtree([o["geom"] for o in objs])
    alive = [True] * len(objs)

    def near(g, r):
        return [k for k in tree.query(g.buffer(r)) if alive[int(k)]]

    OUTER = {"top", "bottom"}

    def dist_other(g, net, layers, r, skip=(), hole=False):
        """hole=True: the hole rule as check.ts measures it - copper on the outer layers and via pads"""
        best = 9.0
        for k in near(g, r):
            o = objs[int(k)]
            if o["net"] == net or int(k) in skip or not (o["layers"] & layers): continue
            if hole and o["kind"] != "via" and not (o["layers"] & OUTER): continue
            best = min(best, g.distance(o["geom"]))
        return best

    def ddr_dist(g, layers):
        best = 9.0
        for k in near(g, 0.6):
            o = objs[int(k)]
            if isddr(o["net"]) and (o["layers"] & layers): best = min(best, g.distance(o["geom"]))
        return best

    vias = [k for k, o in enumerate(objs) if o["kind"] == "via"]
    moves, unfixed = [], []
    for k in vias:
        v = objs[k]; c = Point(v["xy"])
        if dist_other(c, v["net"], v["layers"], NEED_V + 0.05, {k}, hole=True) >= NEED_V + EPS: continue
        att = [j for j in near(c, 0.3) if objs[int(j)]["kind"] == "trace" and objs[int(j)]["net"] == v["net"]
               and min(math.dist(v["xy"], objs[int(j)]["seg"][0]), math.dist(v["xy"], objs[int(j)]["seg"][1])) < 0.01]
        att = [int(j) for j in att]
        land = next((objs[int(j)]["geom"] for j in near(c, 0.01) if objs[int(j)]["kind"] == "pad" and objs[int(j)]["net"] == v["net"]
                     and objs[int(j)]["geom"].contains(c)), None)
        dmax = 0.05 if isddr(v["net"]) else 0.12
        found = None
        r = 0.005
        while r <= dmax + 1e-9 and found is None:
            for a in range(24):
                th = 2 * math.pi * a / 24
                nx, ny = v["xy"][0] + r * math.cos(th), v["xy"][1] + r * math.sin(th)
                nc = Point(nx, ny)
                if land is not None and not land.contains(nc): continue
                skip = {k} | set(att)
                if dist_other(nc, v["net"], v["layers"], NEED_V + 0.05, skip, hole=True) < NEED_V + EPS: continue
                if dist_other(nc.buffer(PAD_R, 16), v["net"], v["layers"], NEED_T + 0.05, skip) < NEED_T + EPS: continue
                ok = True; newsegs = []
                for j in att:
                    pa, pb, w = objs[j]["seg"]
                    pa2 = (nx, ny) if math.dist(pa, v["xy"]) < 0.01 else pa
                    pb2 = (nx, ny) if math.dist(pb, v["xy"]) < 0.01 else pb
                    g = (LineString([pa2, pb2]) if pa2 != pb2 else Point(pa2)).buffer(w / 2, 8)
                    if dist_other(g, v["net"], objs[j]["layers"], NEED_T + 0.05, skip) < NEED_T + EPS: ok = False; break
                    if not isddr(v["net"]):
                        d0 = ddr_dist(objs[j]["geom"], objs[j]["layers"])
                        if d0 < 0.5 and ddr_dist(g, objs[j]["layers"]) < d0 - 1e-6: ok = False; break
                    newsegs.append((j, g, (pa2, pb2, w)))
                if not ok: continue
                if not isddr(v["net"]):
                    pg = nc.buffer(PAD_R, 16); d0 = ddr_dist(v["geom"], v["layers"])
                    if d0 < 0.5 and ddr_dist(pg, v["layers"]) < d0 - 1e-6: continue
                found = (nx, ny, newsegs); break
            r += 0.005
        if found is None:
            unfixed.append((round(v["xy"][0], 3), round(v["xy"][1], 3), v["net"])); continue
        nx, ny, newsegs = found
        # update the model (replace the via and its segments by new objects)
        alive[k] = False
        objs.append(dict(v, geom=Point(nx, ny).buffer(PAD_R, 16), xy=(nx, ny))); alive.append(True)
        for j, g, seg in newsegs:
            alive[j] = False; objs.append(dict(objs[j], geom=g, seg=seg)); alive.append(True)
        tree = STRtree([o["geom"] for o in objs])
        moves.append(dict(net=v["net"], old=[v["xy"][0] + CX, v["xy"][1] + CY], new=[nx + CX, ny + CY]))
    # write the moves into the sources (plan coordinates)
    def mv(pt, mvs):
        for m in mvs:
            if math.hypot(pt["x"] - m["old"][0], pt["y"] - m["old"][1]) < 0.01:
                pt["x"], pt["y"] = round(m["new"][0], 6), round(m["new"][1], 6); return True
        return False
    hit = 0
    for v in plan["vias"]: hit += mv(v, moves)
    for p in plan["paths"]:
        for q in p["pts"]: mv(q, moves)
    for r in routes["nets"].values():
        for v in r["vias"]: hit += mv(v, moves)
        for s in r["segs"]:
            for q in s["pts"]: mv(q, moves)
    for t in ddr["traces"]:
        for q in t["route"]:
            if mv(q, moves) and q["route_type"] == "via": hit += 1
    # pours of other nets cut back around the moved vias
    out = []
    for q in pours:
        if q["net"].startswith("DDR_"): out.append(q); continue
        poly = Polygon([(v["x"], v["y"]) for v in q["outer"]], [[(v["x"], v["y"]) for v in h] for h in q.get("holes", [])]).buffer(0)
        cuts = [Point(m["new"]).buffer(PAD_R + 0.13, 16) for m in moves if m["net"] != q["net"] and poly.distance(Point(m["new"])) < PAD_R + 0.14]
        if not cuts: out.append(q); continue
        rest = poly.difference(unary_union(cuts))
        for p in getattr(rest, "geoms", [rest]):
            if p.geom_type != "Polygon" or p.area < 0.003: continue
            out.append(dict(layer=q["layer"], net=q["net"], outer=[dict(x=round(x, 6), y=round(y, 6)) for x, y in p.exterior.coords[:-1]],
                            holes=[[dict(x=round(x, 6), y=round(y, 6)) for x, y in h.coords[:-1]] for h in p.interiors], area=p.area))
    (M / "plan.json").write_text(json.dumps(plan, indent=1)); (M / "pours.json").write_text(json.dumps(out))
    (M / "routes.json").write_text(json.dumps(routes, indent=1)); ddrp.write_text(json.dumps(ddr))
    (M / "dist/via-nudge.json").write_text(json.dumps(dict(moves=moves, unfixed=unfixed), indent=1))
    big = max((math.dist(m["old"], m["new"]) for m in moves), default=0)
    print(f"via nudge: {len(moves)} vias moved (largest {big:.3f} mm, {hit} source records updated), {len(unfixed)} not fixable: {unfixed[:10]}")
    return 1 if unfixed else 0


if __name__ == "__main__":
    raise SystemExit(main())
