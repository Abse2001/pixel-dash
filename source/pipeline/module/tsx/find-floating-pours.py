# Lists the pours of the released board (index.circuit.json) that no copper of their net reaches: no pad, via or
# trace of the net touches them, directly or through other pours of the net on the same layer. tscircuit removes such
# floating copper when it builds a board, so gen-board-data.ts gives each of them a net of its own (FLOAT_<net>) to keep
# the copper as released. Writes floating-pours.json next to this script.
# Usage: python3 source/pipeline/module/tsx/find-floating-pours.py
import json, os, collections
from shapely.geometry import Polygon, Point, LineString, box
from shapely.strtree import STRtree
HERE = os.path.dirname(os.path.abspath(__file__))
A = json.load(open(HERE + "/../../../../index.circuit.json"))
nn = {e["source_net_id"]: e["name"] for e in A if e["type"] == "source_net"}
port_net = {}
for t in A:
    if t["type"] == "source_trace":
        ids = t.get("connected_source_net_ids") or []
        for p in t["connected_source_port_ids"]:
            port_net[p] = nn.get(ids[0]) if ids else None
pcb_port_net = {e["pcb_port_id"]: port_net.get(e["source_port_id"]) for e in A if e["type"] == "pcb_port"}
nodes = []  # (layer, net, geometry, pour id or None)
for v in A:
    if v["type"] == "pcb_via":
        for l in v["layers"]: nodes.append((l, v["net_name"], Point(v["x"], v["y"]).buffer(v["outer_diameter"] / 2), None))
for t in A:
    if t["type"] == "pcb_trace":
        r = t["route"]
        for a, b in zip(r, r[1:]):
            if a["route_type"] == "wire" and b["route_type"] == "wire" and a["layer"] == b["layer"]:
                nodes.append((a["layer"], t["net_name"], LineString([(a["x"], a["y"]), (b["x"], b["y"])]).buffer(a["width"] / 2), None))
for p in A:
    if p["type"] == "pcb_smtpad" and p.get("pcb_port_id") and pcb_port_net.get(p["pcb_port_id"]):
        g = Point(p["x"], p["y"]).buffer(p["radius"]) if p["shape"] == "circle" else box(p["x"] - p["width"] / 2, p["y"] - p["height"] / 2, p["x"] + p["width"] / 2, p["y"] + p["height"] / 2)
        nodes.append((p["layer"], pcb_port_net[p["pcb_port_id"]], g, None))
pours = {}
for p in A:
    if p["type"] != "pcb_copper_pour": continue
    b = p["brep_shape"]
    g = Polygon([(q["x"], q["y"]) for q in b["outer_ring"]["vertices"]], [[(q["x"], q["y"]) for q in r["vertices"]] for r in b.get("inner_rings", [])])
    pours[p["pcb_copper_pour_id"]] = (p["layer"], p["net_name"], g)
    nodes.append((p["layer"], p["net_name"], g, p["pcb_copper_pour_id"]))
parent = list(range(len(nodes)))
def find(i):
    while parent[i] != i:
        parent[i] = parent[parent[i]]; i = parent[i]
    return i
tree = STRtree([n[2] for n in nodes])
for i, (layer, net, g, _) in enumerate(nodes):
    for j in tree.query(g):
        j = int(j)
        if j <= i or find(i) == find(j): continue
        l2, n2, g2, _ = nodes[j]
        if l2 == layer and n2 == net and g.distance(g2) <= 1e-6: parent[find(j)] = find(i)
terminal_roots = {find(i) for i, n in enumerate(nodes) if n[3] is None}
floating = [{"id": n[3], "layer": n[0], "net": n[1], "area": round(n[2].area, 6)} for i, n in enumerate(nodes) if n[3] and find(i) not in terminal_roots]
floating.sort(key=lambda f: -f["area"])
json.dump(floating, open(HERE + "/floating-pours.json", "w"), indent=0)
by = collections.Counter((f["layer"], f["net"]) for f in floating)
print(f"{len(floating)} of {len(pours)} pours reach no pad, via or trace of their net; {sum(f['area'] for f in floating):.3f} mm2")
for k, n in sorted(by.items(), key=lambda kv: -sum(f["area"] for f in floating if (f["layer"], f["net"]) == kv[0]))[:12]:
    print(f"  {k[0]:7s} {k[1]:12s} {n:3d} pours, {sum(f['area'] for f in floating if (f['layer'], f['net']) == k):8.3f} mm2")
