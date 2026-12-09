# Compares a render of index.tsx with the released board (index.circuit.json): every pad (layer, position, shape,
# size, net), every trace segment (layer, width, end points, net), every via (position, size, layers, net) and the pour
# copper of each layer and net (shapely union, symmetric difference). Prints MATCH or the differences; exit 1 if any.
# Usage: python3 source/pipeline/module/tsx/compare.py <render.circuit.json> [release.circuit.json]
import json, sys, os, collections
from shapely.geometry import Polygon
from shapely.ops import unary_union
R = os.path.dirname(os.path.abspath(__file__)) + "/../../../.."
B = json.load(open(sys.argv[1]))
A = json.load(open(sys.argv[2] if len(sys.argv) > 2 else R + "/index.circuit.json"))
def rd(v): return round(v, 4)
def index(cj):
    by = collections.defaultdict(list)
    for e in cj: by[e["type"]].append(e)
    return by
class Nets:
    """net name of a source_trace / source_port / pcb_port / pcb_via / pcb_trace"""
    def __init__(s, cj):
        by = index(cj)
        nn = {e["source_net_id"]: e["name"] for e in by["source_net"]}
        pcb_by_src = {p["source_port_id"]: p for p in by["pcb_port"]}
        s.copper = collections.defaultdict(set)
        for t in by["pcb_trace"]:
            if t.get("net_name"): s.copper[t.get("source_trace_id")].add(t["net_name"])
        s.trace = {}
        for t in by["source_trace"]:
            ids = t.get("connected_source_net_ids") or []
            name = nn.get(ids[0]) if ids else None
            if not name and len(s.copper.get(t["source_trace_id"], ())) == 1: name = next(iter(s.copper[t["source_trace_id"]]))
            if not name:  # a two-pad net joined only by the via in its pads (the release names it on that via)
                ends = [pcb_by_src.get(p) for p in t["connected_source_port_ids"]]
                vs = {v.get("net_name") for v in by["pcb_via"] if all(e and abs(v["x"] - e["x"]) < 0.2 and abs(v["y"] - e["y"]) < 0.2 for e in ends)}
                if len(vs) == 1: name = vs.pop()
            s.trace[t["source_trace_id"]] = name
        s.port = {}
        for t in by["source_trace"]:
            for p in t["connected_source_port_ids"]:
                if s.trace[t["source_trace_id"]]: s.port[p] = s.trace[t["source_trace_id"]]
        s.pcb_port = {p["pcb_port_id"]: s.port.get(p["source_port_id"]) for p in by["pcb_port"]}
        # nets of connectivity keys (a via of the render names only its net's key)
        s.key = {}
        for e in by["source_trace"] + by["source_net"]:
            k = e.get("subcircuit_connectivity_map_key")
            n = s.trace.get(e.get("source_trace_id")) if e["type"] == "source_trace" else e["name"]
            if k and n: s.key[k] = n
        s.nn = nn
    def of_trace(s, t): return t.get("net_name") or s.trace.get(t.get("source_trace_id"))
    def of_via(s, v):
        return v.get("net_name") or s.key.get(v.get("subcircuit_connectivity_map_key")) or s.nn.get(v.get("source_net_id"))
    def of_pour(s, p): return p.get("net_name") or s.nn.get(p.get("source_net_id"))
NA, NB = Nets(A), Nets(B)
ok = True
def report(name, ca, cb):
    global ok
    d1, d2 = ca - cb, cb - ca
    print(f"{name}: release {sum(ca.values())}, tsx {sum(cb.values())}, missing {sum(d1.values())}, extra {sum(d2.values())}")
    if d1 or d2:
        ok = False
        print("  e.g. missing", list(d1)[:3], "\n  extra", list(d2)[:3])
# ---------- pads ----------
VIRTUAL = {c["source_component_id"] for c in A if c["type"] == "source_component" and c["name"].startswith("TP_")}
def pads(cj, nets):
    out = collections.Counter()
    for p in cj:
        if p["type"] != "pcb_smtpad": continue
        size = (rd(p["radius"]),) if p["shape"] == "circle" else (rd(p["width"]), rd(p["height"]), rd(p.get("ccw_rotation", 0) or 0))
        out[(p["layer"], p["shape"], rd(p["x"]), rd(p["y"]), size, nets.pcb_port.get(p.get("pcb_port_id")))] += 1
    return out
report("pads (layer, shape, position, size, net)", pads(A, NA), pads(B, NB))
def paste(cj): return collections.Counter((p["layer"], p["shape"], rd(p["x"]), rd(p["y"])) for p in cj if p["type"] == "pcb_solder_paste")
report("solder paste openings", paste(A), paste(B))
holes = lambda cj: collections.Counter((rd(h["x"]), rd(h["y"]), rd(h["hole_diameter"])) for h in cj if h["type"] == "pcb_hole")
report("holes", holes(A), holes(B))
# ---------- trace segments ----------
def segs(cj, nets):
    s = collections.Counter()
    for t in cj:
        if t["type"] != "pcb_trace": continue
        net = nets.of_trace(t)
        r = t["route"]
        for a, b in zip(r, r[1:]):
            if a.get("route_type") != "wire" or b.get("route_type") != "wire" or a["layer"] != b["layer"]: continue
            k = tuple(sorted([(rd(a["x"]), rd(a["y"])), (rd(b["x"]), rd(b["y"]))]))
            if k[0] == k[1]: continue
            s[(a["layer"], rd(a["width"]), k, net)] += 1
    return s
report("trace segments (layer, width, ends, net)", segs(A, NA), segs(B, NB))
# ---------- vias ----------
def vias(cj, nets):
    return collections.Counter((rd(v["x"]), rd(v["y"]), rd(v["outer_diameter"]), rd(v["hole_diameter"]), tuple(v["layers"]), nets.of_via(v)) for v in cj if v["type"] == "pcb_via")
report("vias (position, size, layers, net)", vias(A, NA), vias(B, NB))
# ---------- pours ----------
floating = collections.Counter()
def pours(cj, nets):
    shapes = collections.defaultdict(list)
    for p in cj:
        if p["type"] != "pcb_copper_pour": continue
        b = p["brep_shape"]
        poly = Polygon([(q["x"], q["y"]) for q in b["outer_ring"]["vertices"]], [[(q["x"], q["y"]) for q in r["vertices"]] for r in b.get("inner_rings", [])])
        net = nets.of_pour(p)
        if net and net.startswith("FLOAT_"):  # a floating pour kept on a net of its own (gen-board-data.ts)
            net = net[len("FLOAT_"):]; floating[cj is B] += 1
        shapes[(p["layer"], net)].append(poly.buffer(0))
    return {k: unary_union(v) for k, v in shapes.items()}
pa, pb = pours(A, NA), pours(B, NB)
total = 0
for k in sorted(set(pa) | set(pb), key=str):
    a, b = pa.get(k), pb.get(k)
    if a is None or b is None:
        area = (a if a is not None else b).area; total += area
        if area > 1e-4: ok = False
        print(f"pour {k}: only in {'tsx' if a is None else 'release'} ({area:.2e} mm2){'  <-- DIFF' if area > 1e-4 else ''}"); continue
    d = a.symmetric_difference(b).area; total += d
    if d > 1e-4:
        ok = False; print(f"pour {k}: release {a.area:.4f} mm2, tsx {b.area:.4f} mm2, differing copper {d:.5f} mm2  <-- DIFF")
print(f"floating pours (no copper of their net reaches them) drawn on FLOAT_<net> nets in tsx: {floating[True]}")
print(f"pours: {len(pa)} layer/net groups in the release, {len(pb)} in tsx; total differing copper {total:.6f} mm2 (pour count release {sum(1 for e in A if e['type']=='pcb_copper_pour')}, tsx {sum(1 for e in B if e['type']=='pcb_copper_pour')})")
# ---------- parts ----------
comp = lambda cj: {c["name"] for c in cj if c["type"] == "source_component"}
ca, cb = comp(A), comp(B)
print(f"components: release {len(ca)}, tsx {len(cb)}; only in release: {sorted(ca - cb)}; only in tsx: {sorted(cb - ca)}")
print("MATCH" if ok else "DIFFERENT")
sys.exit(0 if ok else 1)
