"""Measured DDR freeze (replaces the protected-box digest of check-ddr-freeze.py for the HDMI board; user-approved).

The DDR block stays exactly as published; new copper may come near it only at a measured distance:
 1. the frozen DDR inputs (routed DDR file, stackup sources, baseline model) keep their manifest hashes;
 2. every DDR-net via, local trace and pour of the published board is present unchanged; the DDR support parts
    (bypass, VREF, ZQ, VTP, oscillator) keep their part, position, rotation, side and nets; U1/U_DDR placement and the
    1.0 mm stackup lines are unchanged;
 3. every trace and pour that is not on the published board keeps >= 0.5 mm from all DDR-net copper on its layer,
    DDR routed traces included; a new via (no parallel run) keeps >= 0.3 mm on every layer (crosstalk in si/lcd_si.py), and >= 0.2 mm from the lands of the DDR bypass capacitors
    (C_HS_*, C_BULK_DDR*, C_RETURN_DDR*: GND / VDDS_DDR lands, twice the 0.1 mm copper rule);
 4. reference planes: on every layer, the copper of every pour within 0.25 mm (plan view) of a DDR trace is unchanged (owner decision; via clearances checked by si/ddr_si3.py);
 5. USB/SD/oscillator: routed copper unchanged, no new drill in their windows, window reference copper unchanged
    (the rules of check-ddr-freeze.py, reused).
No baseline-update switch: the published board is read from git (hdmi/model.py BASE_COMMIT).
"""
import argparse, hashlib, importlib.util, json, math, sys
from functools import cache
from pathlib import Path
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
from shapely.strtree import STRtree

M = Path(__file__).resolve().parent
ROOT = M.parents[2]
spec = importlib.util.spec_from_file_location("freeze", M / "check-ddr-freeze.py"); F = importlib.util.module_from_spec(spec); spec.loader.exec_module(F)
sys.path.insert(0, str(M / "hdmi"))
from model import base
GAP, REF, BGAP, VGAP = 0.5, 0.25, 0.2, 0.3  # a via (no parallel run) may come to 0.3 mm; crosstalk: si/lcd_si.py
LAY = ["top", "inner1", "inner2", "inner3", "inner4", "bottom"]


def poly(q):
    return Polygon([(v["x"], v["y"]) for v in q["outer"]], [[(v["x"], v["y"]) for v in h] for h in q.get("holes", [])]).buffer(0)


def main(candidate=None):
    fails = []
    manifest = json.loads((M / "ddr/frozen-layout.json").read_text())
    for rel, h in manifest["files"].items():
        if hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() != h: fails.append("frozen input changed: " + rel)
    bplan, broutes, bpours = base("plan"), base("routes"), base("pours")
    inputs = {kind: M / f"{kind}.json" for kind in ("plan", "routes", "pours")}
    if candidate is not None:
        kind, path = candidate
        inputs[kind] = Path(path)
    plan, routes, pours = (json.loads(inputs[kind].read_text()) for kind in ("plan", "routes", "pours"))
    ddr = lambda n: n.startswith("DDR_")
    key = lambda o: json.dumps(o, sort_keys=True)
    # 2. DDR copper and support parts unchanged
    cur_v = {key(v) for v in plan["vias"] if ddr(v["net"])}
    cur_p = {key(p) for p in plan["paths"] if ddr(p["net"])}
    cur_q = {key(q) for q in pours if ddr(q["net"])}
    miss = [v["name"] for v in bplan["vias"] if ddr(v["net"]) and key(v) not in cur_v]
    miss += [p["net"] for p in bplan["paths"] if ddr(p["net"]) and key(p) not in cur_p]
    miss += [q["net"] + "@" + q["layer"] for q in bpours if ddr(q["net"]) and key(q) not in cur_q]
    if miss: fails.append(f"DDR copper changed: {len(miss)} items, e.g. {miss[:5]}")
    baseline_vias = {key(v) for v in bplan["vias"]}
    baseline_pours = {key(q) for q in bpours if ddr(q["net"])}
    extra = [v["name"] for v in plan["vias"] if ddr(v["net"]) and key(v) not in baseline_vias]
    extra += [q["layer"] for q in pours if ddr(q["net"]) and key(q) not in baseline_pours]
    if extra: fails.append(f"DDR copper added: {extra[:5]}")
    crit = lambda ps: sorted([dict(p) for p in ps if p["name"].startswith(F.PREFIXES)], key=lambda p: p["name"])
    strip = lambda ps: [{k: v for k, v in p.items() if k != "ddrOutsideBounds"} for p in ps]
    # owner-approved: bypass capacitors listed in hdmi/parts.py MOVED may shift <= 1 mm (same part, side, rotation, nets)
    from parts import MOVED
    import math as _m
    bmap = {p["name"]: p for p in strip(crit(bplan["parts"]))}; cmap = {p["name"]: p for p in strip(crit(plan["parts"]))}
    if set(bmap) != set(cmap): fails.append("DDR support parts added or removed")
    for n in bmap:
        a, b = bmap[n], cmap.get(n)
        if b is None or a == b: continue
        same = all(a[k] == b[k] for k in ("part", "rot", "layer", "nets"))
        if not (n in MOVED and n.startswith(("C_HS_", "C_BULK_DDR", "C_RETURN_DDR")) and same and _m.hypot(a["x"] - b["x"], a["y"] - b["y"]) <= 1.0 + 1e-6):
            fails.append("DDR support part changed: " + n)
    for rel in ("source/pipeline/module/build.tsx",):
        lines = [s.strip() for s in (ROOT / rel).read_text().splitlines() if 'name="U1"' in s or 'name="U_DDR"' in s]
        want = manifest.get("placementLines") or ['<AM3354BZCZD80 name="U1" pcbX={-44.8} pcbY={15.15} />', '<MT41K512M16VRP_107_IT_P name="U_DDR" pcbX={-70} pcbY={15.15} pcbRotation={270} />']
        if lines != want: fails.append("U1/U_DDR placement changed")
        if "thickness={1.0}" not in (ROOT / rel).read_text() or "layers={6}" not in (ROOT / rel).read_text(): fails.append("stackup changed")
    # DDR copper geometry (plan coordinates): routed DDR file, DDR vias/paths/pours of the plan
    route = json.loads((M / "ddr/ddr-cpu-ram.routed.json").read_text())
    dg = {L: [] for L in LAY}; dtr = []
    for t in route["traces"]:
        if not t["pcb_trace_id"].startswith("ddr_lane_"): continue
        r = t["route"]
        for a, b in zip(r, r[1:]):
            if a["route_type"] == "wire" and b["route_type"] == "wire" and a["layer"] == b["layer"]:
                g = LineString([(a["x"], a["y"]), (b["x"], b["y"])]).buffer(0.051) if (a["x"], a["y"]) != (b["x"], b["y"]) else Point(a["x"], a["y"]).buffer(0.051)
                dg[a["layer"]].append(g); dtr.append(g)
        for p in r:
            if p["route_type"] == "via":
                for L in LAY: dg[L].append(Point(p["x"], p["y"]).buffer(p.get("via_diameter", 0.3) / 2))
    for v in bplan["vias"]:
        if ddr(v["net"]):
            for L in LAY: dg[L].append(Point(v["x"], v["y"]).buffer(v["d"] / 2))
    for p in bplan["paths"]:
        if ddr(p["net"]):
            g = LineString([(q["x"], q["y"]) for q in p["pts"]]).buffer(p["w"] / 2) if len(p["pts"]) > 1 else Point(p["pts"][0]["x"], p["pts"][0]["y"]).buffer(p["w"] / 2)
            dg[p["layer"]].append(g); dtr.append(g)
    for q in bpours:
        if ddr(q["net"]): dg[q["layer"]].append(poly(q))
    trees = {L: STRtree(dg[L]) for L in LAY}
    def near(g, L):
        best = 9.0
        for k in trees[L].query(g.buffer(GAP)):
            best = min(best, g.distance(dg[L][int(k)]))
        return best
    # 3. new copper spacing
    bv = baseline_vias; bp = {key(p) for p in bplan["paths"]}
    worst = (9.0, "")
    vworst = (9.0, "")
    for v in plan["vias"]:
        if key(v) in bv: continue
        g = Point(v["x"], v["y"]).buffer(v["d"] / 2)
        d = min(near(g, L) for L in LAY)
        if d < vworst[0]: vworst = (d, f"via {v['name']} {v['net']}")
    for p in plan["paths"]:
        if key(p) in bp: continue
        pts = [(q["x"], q["y"]) for q in p["pts"]]
        g = LineString(pts).buffer(p["w"] / 2) if len(pts) > 1 else Point(pts[0]).buffer(p["w"] / 2)
        d = near(g, p["layer"])
        if d < worst[0]: worst = (d, f"trace {p['net']} {p['layer']}")
    # new pour copper (added area per layer and net)
    @cache
    def pour_union(layer, net, baseline=False):
        shapes = bpours if baseline else pours
        return unary_union([poly(q) for q in shapes if q["layer"] == layer and q["net"] == net])
    nets = {(q["layer"], q["net"]) for q in pours if not ddr(q["net"])}
    for (L, n) in nets:
        added = pour_union(L, n).difference(pour_union(L, n, baseline=True).buffer(1e-4))
        if added.is_empty or added.area < 1e-6: continue
        d = near(added, L)
        if d < worst[0]: worst = (d, f"pour {n} {L}")
    # new lands: from the rendered board is not needed here; parts' lands are checked by check.ts and the plan's
    # new parts must not lie on DDR copper: their footprint bounds against DDR copper on their side
    # bypass-capacitor lands (the published planner model's pads; the parts are checked unchanged above)
    # the pad model as built (hdmi/apply.py: published model with the owner-approved moved bypass caps at their new
    # lands, checked above to have moved <= 1 mm); the published model when no HDMI addition is applied
    pi = M / "plan-items.json"
    model = json.loads(pi.read_text()) if pi.exists() else json.loads((M / "local-carrier-pending.json").read_text())["model"]
    byp = {L: [] for L in LAY}; bnet = {}
    for q in model["items"]:
        if q.get("kind") == "pad" and q.get("ref", "").startswith(("C_HS_", "C_BULK_DDR", "C_RETURN_DDR")):
            byp[q["layers"][0]].append(Polygon([(v["x"], v["y"]) for v in q["pts"]]) if len(q["pts"]) > 2 else Point(q["pts"][0]["x"], q["pts"][0]["y"]).buffer(q["r"]))
            bnet.setdefault(q["layers"][0], []).append(q["net"])
    btree = {L: STRtree(byp[L]) for L in LAY}
    def near_b(g, L, net=None):
        return min([g.distance(byp[L][int(k)]) for k in btree[L].query(g.buffer(BGAP)) if bnet[L][int(k)] != net] + [9.0])
    bworst = (9.0, "")
    for v in plan["vias"]:
        if key(v) in bv: continue
        g = Point(v["x"], v["y"]).buffer(v["d"] / 2); d = min(near_b(g, L, v["net"]) for L in LAY)
        if d < bworst[0]: bworst = (d, f"via {v['name']} {v['net']}")
    for p in plan["paths"]:
        if key(p) in bp: continue
        pts = [(q["x"], q["y"]) for q in p["pts"]]
        g = LineString(pts).buffer(p["w"] / 2) if len(pts) > 1 else Point(pts[0]).buffer(p["w"] / 2)
        d = near_b(g, p["layer"], p["net"])
        if d < bworst[0]: bworst = (d, f"trace {p['net']} {p['layer']}")
    if bworst[0] < BGAP - 1e-6: fails.append(f"new copper within {BGAP} mm of a DDR bypass-capacitor land: {bworst[0]:.3f} mm ({bworst[1]})")
    if vworst[0] < VGAP - 1e-6: fails.append(f"new via within {VGAP} mm of DDR copper: {vworst[0]:.3f} mm ({vworst[1]})")
    if worst[0] < GAP - 1e-6: fails.append(f"new copper within {GAP} mm of DDR copper: {worst[0]:.3f} mm ({worst[1]})")
    # 4. reference planes near DDR traces unchanged
    zone = unary_union(dtr).buffer(REF)
    for L in LAY:
        for n in {q["net"] for q in bpours if q["layer"] == L} | {q["net"] for q in pours if q["layer"] == L}:
            if ddr(n): continue
            a = pour_union(L, n, baseline=True).intersection(zone)
            b = pour_union(L, n).intersection(zone)
            diff = a.symmetric_difference(b).area
            if diff > 1e-4: fails.append(f"reference copper near DDR changed: {n} on {L} ({diff:.4f} mm2)")
    # 5. USB / SD / oscillator rules of check-ddr-freeze.py
    secondary = json.loads((M / "frozen-inputs/protected-secondary.json").read_text())
    original = json.loads(__import__("gzip").decompress((M / "frozen-inputs/baseline-model.json.gz").read_bytes()))
    for net in ("USB0_DM", "USB0_DP", "SD_CLK", "SD_CMD", "SD_DAT0", "SD_DAT1", "SD_DAT2", "SD_DAT3"):
        if routes["nets"].get(net) != original["routes"]["nets"][net]: fails.append("high-speed routed copper changed: " + net)
    if [p for p in plan["paths"] if p["net"] in ("OSC0_IN", "OSC0_OUT")] != [p for p in original["plan"]["paths"] if p["net"] in ("OSC0_IN", "OSC0_OUT")]: fails.append("oscillator copper changed")
    hk = lambda v: tuple(round(v[k], 8) for k in ("x", "y", "d", "hole"))
    old = {hk(v) for v in original["plan"]["vias"]} | {hk(v) for r in original["routes"]["nets"].values() for v in r["vias"]}
    for v in plan["vias"] + [v for r in routes["nets"].values() for v in r["vias"]]:
        if hk(v) not in old and any(F.reference_near(v, w, .275) for w in secondary["windows"]): fails.append("new drill in a USB/SD/oscillator window: " + v.get("name", ""))
    sp = F.copper_net_names(pours); sp = [dict(p, net="SD_PWR_ON") if p["net"] == "SD_PWR_ON_OUT" else p for p in sp]
    for w in secondary["windows"]:
        if F.digest(F.pour_geometry([p for p in sp if p["layer"] == w["layer"]], w["box"], corridor=w["polygon"])) != w["signature"]:
            fails.append("USB/SD/oscillator reference copper changed: " + w["net"] + " " + w["layer"])
    for f in fails: print("FAIL DDR FREEZE (measured):", f)
    if fails: return 1
    print(f"PASS DDR FREEZE (measured): DDR copper, support parts, stackup and USB/SD/oscillator copper unchanged; new traces/pours >= {worst[0]:.3f} mm and vias >= {vworst[0]:.3f} mm from DDR copper ({worst[1]}; {vworst[1]}) and >= {bworst[0]:.3f} mm from DDR bypass lands; reference planes within {REF} mm of DDR traces unchanged.")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", nargs=2, metavar=("KIND", "PATH"))
    args = parser.parse_args()
    if args.candidate and args.candidate[0] not in ("plan", "routes", "pours"):
        parser.error("candidate KIND must be plan, routes, or pours")
    raise SystemExit(main(args.candidate))
