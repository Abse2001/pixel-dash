"""DDR reference-plane check for new vias (owner decision: plane kept uncut within 0.25 mm of DDR traces).
Every new via cuts a clearance hole (pad 0.15 mm + 0.13 mm pull-back = 0.28 mm radius) in the planes it passes. For each
DDR trace whose reference plane (the plane layer next to its signal layer) has such a hole within 0.4 mm (plan view):
  - return current density in the plane under a microstrip/stripline ~ 1/(1+(x/H)^2) (x from trace centre, H = height
    to that plane); the fraction intercepted by the hole is integrated over its chord width;
  - the trace inductance over the hole length rises by that fraction (conservative: all intercepted current detours),
    so Z rises by sqrt(1+f); the reflection of that short section at the DDR3 edge (tr = 300 ps at the ball, 20-80 %)
    is 2*rho*td/tr; budget 1 % of VDD (13.5 mV);
  - the detouring current adds mutual inductance to a neighbour (ground-bounce estimate): same fraction * L*di/dt
    over the hole length, budget 10 mV of the 45 mV DDR3L AC margin (as si/lcd_si.py via crosstalk).
Reads dist/module.circuit.json (built board). PASS/FAIL printed."""
import json, math, sys
from pathlib import Path
from shapely.geometry import Point, LineString
from shapely.strtree import STRtree
M = Path(__file__).resolve().parents[1]
cj = json.loads((M / "dist/module.circuit.json").read_text())
base = json.loads(__import__("gzip").decompress((M / "frozen-inputs/baseline-model.json.gz").read_bytes()))
CX, CY = -50.2, 17.0
oldv = {(round(v["x"] - CX, 3), round(v["y"] - CY, 3)) for v in base["plan"]["vias"]} | {(round(v["x"] - CX, 3), round(v["y"] - CY, 3)) for r in base["routes"]["nets"].values() for v in r["vias"]}
HOLE = 0.15 + 0.13
# signal layer -> (reference plane layers, height mm) : outer over 0.076-0.12 mm prepreg (use the larger, worst), inner3
# between inner2 (VDDS_DDR) and inner4 (GND)
REF = {"top": [("inner1", 0.12)], "bottom": [("inner4", 0.12)], "inner3": [("inner2", 0.25), ("inner4", 0.27)]}
Z0, TR, VDD, LPM = 50.0, 300e-12, 1.35, 3.0e-7  # ohm, s, V, H/m (approx loop inductance per metre)
VEFF = 3e8 / math.sqrt(3.2)
ddr = []
for e in cj:
    if e["type"] == "pcb_trace" and (e.get("net_name") or "").startswith("DDR_"):
        r = e["route"]
        for a, b in zip(r, r[1:]):
            if a.get("route_type") == "wire" and b.get("route_type") == "wire" and a["layer"] == b["layer"] and (a["x"], a["y"]) != (b["x"], b["y"]):
                ddr.append((e["net_name"], a["layer"], LineString([(a["x"], a["y"]), (b["x"], b["y"])]), a["width"]))
tree = STRtree([d[2] for d in ddr])
plan = json.loads((M / "plan.json").read_text())
newv = [(v["x"] - CX, v["y"] - CY, v["net"]) for v in plan["vias"] if v["name"].startswith("V_HDMI_")]
worst_r, worst_n, nnear, rows = 0.0, 0.0, 0, []
for x, y, net in newv:
    p = Point(x, y)
    for k in tree.query(p.buffer(HOLE + 0.4)):
        dn, layer, seg, w = ddr[int(k)]
        d = seg.distance(p) - HOLE  # plan distance from trace centreline to the hole edge
        if d > 0.4 + w / 2: continue
        nnear += 1
        for plane, H in REF.get(layer, []):
            # fraction of the return current (1/(1+(x/H)^2) density) beyond d on one side, over the hole chord
            f = (math.pi / 2 - math.atan(max(d, 0) / H)) / math.pi
            L = 2 * HOLE * 1e-3
            td = L / VEFF
            rho = (math.sqrt(1 + f) - 1) / (math.sqrt(1 + f) + 1)
            refl = 2 * rho * min(1.0, 2 * td / TR) * VDD
            noise = f * LPM * L * (VDD / Z0) / TR
            worst_r = max(worst_r, refl); worst_n = max(worst_n, noise)
            rows.append((round(d + w / 2, 3), dn, layer, plane, net, round(f * 100, 2), round(refl * 1e3, 3), round(noise * 1e3, 3)))
rows.sort()
for r in rows[:12]: print("  hole edge %.3f mm from %s (%s, ref %s) via %s: return-current share %.2f %%, reflection %.3f mV, coupling %.3f mV" % r)
ok = worst_r < 0.0135 and worst_n < 0.010
print(f"DDR reference-plane via holes: {len(newv)} new vias, {nnear} near DDR traces; worst reflection {worst_r*1e3:.3f} mV (budget 13.5), worst coupling {worst_n*1e3:.3f} mV (budget 10): {'PASS' if ok else 'FAIL'}")
sys.exit(0 if ok else 1)
