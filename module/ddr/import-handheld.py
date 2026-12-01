#!/usr/bin/env python3
"""Takes the handheld signals the DDR core problem routed (the balls the DDR copper boxes in, ball to
connector pin) from the solver's output into module/ddr/handheld-routes.json, which plan.ts keeps as fixed copper and
route.sh starts module/routes.json from, in place of the signal router's
"inner" pass: those signals were routed together with the DDR copper, so they keep that route.

Usage: import-handheld.py <solver routed.json> <module/plan.json> <module/ddr/handheld-routes.json>
"""
import json
import math
import sys

routed_path, plan_path, out_path = sys.argv[1:4]
routed = json.load(open(routed_path))
plan = json.load(open(plan_path))

balls = {k[3:]: v for k, v in plan["ball"].items() if k.startswith("U1.")}
signals = {s["name"]: s["ball"] for s in plan["signals"]}
VIA = {"d": 0.3, "hole": 0.1}


def r4(v):
    return round(v, 4)


nets = {}
for trace in routed["traces"]:
    name = trace.get("connection_name")
    if name not in signals or not trace["pcb_trace_id"].startswith("net_"):
        continue
    net = nets.setdefault(name, {"ball": signals[name], "segs": [], "vias": [], "length": 0.0})
    run = None
    for p in trace["route"]:
        if p["route_type"] == "via":
            v = {"x": r4(p["x"]), "y": r4(p["y"]), **VIA}
            if not any(math.hypot(o["x"] - v["x"], o["y"] - v["y"]) < 1e-3 for o in net["vias"]):
                net["vias"].append(v)
            run = None
            continue
        pt = {"x": r4(p["x"]), "y": r4(p["y"])}
        if run is None or run["layer"] != p["layer"]:
            run = {"layer": p["layer"], "pts": [pt]}
            net["segs"].append(run)
        else:
            net["length"] += math.hypot(pt["x"] - run["pts"][-1]["x"], pt["y"] - run["pts"][-1]["y"])
            run["pts"].append(pt)

pins = plan["pins"]  # matched by position: a pin already carries its signal name once the plan is topped up
for name, net in nets.items():
    net["segs"] = [s for s in net["segs"] if len(s["pts"]) > 1]
    ends = [q for s in net["segs"] for q in (s["pts"][0], s["pts"][-1])]
    ball = balls[net["ball"]]
    if min(math.hypot(q["x"] - ball["x"], q["y"] - ball["y"]) for q in ends) > ball["r"]:
        sys.exit(f"{name}: no trace end on ball {net['ball']}")
    # the connector pin its copper ends on (pads are 0.2 x 0.7 mm)
    hit = [p for p in pins if any(abs(q["x"] - p["x"]) <= 0.1 and abs(q["y"] - p["y"]) <= 0.35 for q in ends)]
    if len(hit) != 1:
        sys.exit(f"{name}: ends on {len(hit)} connector pins")
    net["conn"], net["pin"] = hit[0]["conn"], hit[0]["pin"]
    net["length"] = round(net["length"], 2)

missing = [n for n, b in signals.items() if n not in nets and (len(b) == 2 and b[0] in "RTUV" and b[1] in "123456" or b in ("B5", "C5", "C6"))]
if missing:
    sys.exit("boxed-in signals without a route: " + ", ".join(missing))
json.dump({"solved": True, "nets": nets}, open(out_path, "w"))
print(f"{len(nets)} handheld signals taken from the DDR core route: " + ", ".join(sorted(nets)))
