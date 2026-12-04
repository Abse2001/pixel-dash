# Takes the DDR signal copper of a routed AM3354 core (bus-lanes-solver NegotiatedLaneSolver output, nets named
# DDR_*) into the DDR block file plan.ts loads: the block's balls, connections and power-ball vias stay, its
# ddr_lane_* traces are replaced by the new ones under the block's connection names.
# Usage: python3 module/ddr/import-route.py <routed.json> <block.routed.json> <net-names.json> <out.json>
import json, sys
routed, block, names, out = sys.argv[1:5]
r = json.load(open(routed)); b = json.load(open(block)); nm = json.load(open(names))
conn = {net: c for c, net in nm.items()}
new = []
for t in r["traces"]:
    net = t.get("connection_name")
    if not t["pcb_trace_id"].startswith("ddr_lane_") or net not in conn: continue
    new.append(dict(t, connection_name=conn[net], pcb_trace_id="ddr_lane_" + conn[net]))
old = [t for t in b["traces"] if t["pcb_trace_id"].startswith("ddr_lane_")]
assert {t["connection_name"] for t in new} == {t["connection_name"] for t in old}, "net sets differ"
b["traces"] = [t for t in b["traces"] if not t["pcb_trace_id"].startswith("ddr_lane_")] + new
b["allowedLayers"] = ["top", "inner3", "bottom"]
json.dump(b, open(out, "w"))
layers = sorted({p["layer"] for t in new for p in t["route"] if p["route_type"] == "wire"})
print(f"{len(new)} DDR traces ({len(old)} before), layers {layers}")
