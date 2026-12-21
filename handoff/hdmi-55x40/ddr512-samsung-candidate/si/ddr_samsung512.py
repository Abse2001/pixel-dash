# Signal-integrity simulation of the DDR block as routed on three signal layers (top, layer 4, bottom).
# Extends addr_si2.py: every simulated net follows its own route from module/ddr/ddr-cpu-ram.routed.json, cell by cell:
#  - outer-layer sections are microstrip over the layer-2 / layer-5 ground (zo_fd.solve), layer-4 sections are
#    stripline between the VDDS_DDR plane on layer 3 and the ground plane on layer 5 (zo_fd.solve_strip);
#  - the gap to the nearest other DDR trace on the same layer is measured along the route and rounded DOWN to
#    0.1 / 0.2 / 0.3 / 0.408 mm; the victim sits between two aggressors at that gap (the real board has one
#    neighbour at the nearest gap and the other further away: conservative);
#  - a layer change is a through via (0.25 pF, barrel and stub);
#  - JLCPCB publishes no layer table for its 1.0 mm 6-layer build, so the outer prepregs of addr_si2.py are
#    combined with two inner builds (thin middle prepreg / thick middle prepreg);
#  - losses, packages, driver and patterns as in addr_si2.py.
# The address / command levels are judged at the memory ball in the bit window set by the CLOCK's arrival (CK runs on
# the top layer), so a net that is slower than the clock because it runs on layer 4 loses that time from its setup.
# Also printed: the flight time of every DDR net and its skew inside its class, from the same field solutions.
# Usage: python3 module/si/ddr_si3.py
# Set DDR_STACKUP=JLC06101H-3313 to run the supplier's nominal 1.0 mm preset.
# NB=bits and NETS=comma list override the simulation length and selected nets.
import json, math, os, sys, itertools
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zo_fd import solve, solve_strip
HERE = os.path.dirname(os.path.abspath(__file__))
VDD = 1.35; VREF = VDD / 2; c0 = 299792458.0
DZ = 0.4e-3; DT = 1.0e-12; W = 0.102
OUTER = {"1080": (0.0764, 3.91), "3313": (0.0994, 4.10), "2116": (0.1194, 4.16)}  # L1-L2 / L5-L6 prepreg
INNER = {"thin": dict(Hb=0.25, erb=4.6, Ht=0.1088, ert=4.16), "thick": dict(Hb=0.2, erb=4.6, Ht=0.27, ert=4.2)}  # layer 4: core below, prepreg above
GAPS = (0.1, 0.2, 0.3, 0.408)
LAYER_Z = {"top": 0.0, "inner3": 0.524, "bottom": 0.904}  # depth of each signal layer in the 1.0 mm board, mm
stackup = os.environ.get("DDR_STACKUP")
if stackup == "JLC06101H-3313":
    # JLCPCB's calculator specifies 35 µm outer and 15.2 µm inner copper.
    # Layer depths are measured from the centre of L1 to the other copper centres.
    OUTER = {"3313": (0.0994, 4.10)}
    INNER = {stackup: dict(Hb=0.25, erb=4.23, Ht=0.2028, ert=4.40)}
    LAYER_Z = {"top": 0.0, "inner3": 0.6077, "bottom": 0.9974}
elif stackup:
    raise SystemExit(f"Unknown DDR_STACKUP: {stackup}")
CVIA = 0.25e-12
RAC = 2 * np.sqrt(np.pi * 400e6 * 4e-7 * np.pi * 1.72e-8) / (W * 1e-3) * 1.4  # ohm/m at 400 MHz, signal + return

# ---------------- the routes ----------------
block = json.load(open(HERE + "/../ddr/ddr-cpu-ram.routed.json")); names = json.load(open(HERE + "/../ddr/net-names.json"))
routes = {}
for t in block["traces"]:
    if not t["pcb_trace_id"].startswith("ddr_lane_"): continue
    pts = [(p["x"], p["y"], p["layer"]) for p in t["route"] if p["route_type"] == "wire"]
    if pts[0][0] < pts[-1][0]: pts.reverse()  # processor (east) first
    routes[names[t["connection_name"]]] = pts
segs = {l: [] for l in ("top", "inner3", "bottom")}
for n, pts in routes.items():
    for a, b in zip(pts, pts[1:]):
        if a[2] == b[2] and (a[0], a[1]) != (b[0], b[1]): segs[a[2]].append((n, a[0], a[1], b[0], b[1]))
seg_np = {l: (np.array([s[1:] for s in v]), [s[0] for s in v]) for l, v in segs.items()}
def gap_at(net, x, y, layer):
    """copper gap to the nearest other DDR trace on this layer"""
    A, owner = seg_np[layer]
    if not len(A): return 9.0
    ax, ay, bx, by = A.T; dx, dy = bx - ax, by - ay; L2 = dx * dx + dy * dy
    t = np.clip(((x - ax) * dx + (y - ay) * dy) / L2, 0, 1); d = np.hypot(x - ax - t * dx, y - ay - t * dy)
    d[[o == net for o in owner]] = 9.0
    return float(d.min()) - W
def cells_of(net):
    """the route as DZ cells from the processor: (kind, gap bin) per cell, the cells where the layer changes, mm per layer"""
    pts = routes[net]; cells = []; vias = []; per = {"top": 0.0, "inner3": 0.0, "bottom": 0.0, "barrel": 0.0}; carry = 0.0
    for a, b in zip(pts, pts[1:]):
        if a[2] != b[2]: vias.append(len(cells)); per["barrel"] += abs(LAYER_Z[a[2]] - LAYER_Z[b[2]]); continue
        L = math.hypot(b[0] - a[0], b[1] - a[1]); per[a[2]] += L; s = carry
        while s < L:
            f = s / L; g = gap_at(net, a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, a[2])
            cells.append(("sl" if a[2] == "inner3" else "ms", max([q for q in GAPS if q <= max(g, 0.1) + 1e-9])))
            s += DZ * 1e3
        carry = s - L
    return cells, vias, per

# ---------------- field solutions ----------------
_mats = {}
def pair_mats(kind, outer, inner, gap):
    key = (kind, outer if kind == "ms" else inner, gap)
    if key not in _mats:
        d = solve(H=OUTER[outer][0], er=OUTER[outer][1], gap=gap, even=True) if kind == "ms" else solve_strip(gap=gap, even=True, **INNER[inner])
        cg, cga = d["Ceven"] / 2, d["Cair_even"] / 2
        _mats[key] = (cg, (d["Codd"] / 2 - cg) / 2, cga, (d["Cair_odd"] / 2 - cga) / 2)
    return _mats[key]
def line_mats(n, cg, cm, cga, cma):
    def maxwell(g, m):
        C = np.zeros((n, n))
        for i in range(n):
            C[i, i] = g + m * ((i > 0) + (i < n - 1))
            if i: C[i, i - 1] = C[i - 1, i] = -m
        return C
    return np.linalg.inv(maxwell(cga, cma)) / c0 ** 2, maxwell(cg, cm)
_single = {}
def single(kind, outer, inner):
    key = (kind, outer if kind == "ms" else inner)
    if key not in _single: _single[key] = solve(H=OUTER[outer][0], er=OUTER[outer][1]) if kind == "ms" else solve_strip(**INNER[inner])
    return _single[key]  # Z0, sqrt(eff. er)
def flight(net, outer, inner):
    """seconds from ball to ball: each layer at its own velocity, each via by its barrel between the two layers (at
    the stripline velocity) and by the delay its capacitance adds on the line (Z0 * C / 2)"""
    _, vias, per = cells_of_cached(net); zms, sms = single("ms", outer, inner); _, ssl = single("sl", outer, inner)
    return ((per["top"] + per["bottom"]) * sms + (per["inner3"] + per["barrel"]) * ssl) * 1e-3 / c0 + len(vias) * zms * CVIA / 2
_cells = {}
def cells_of_cached(net):
    if net not in _cells: _cells[net] = cells_of(net)
    return _cells[net]

# ---------------- time-domain simulation ----------------
def prbs7(seed):
    r = seed & 0x7F or 1; out = []
    for _ in range(127): b = ((r >> 6) ^ (r >> 5)) & 1; r = ((r << 1) | b) & 0x7F; out.append(b)
    return out
def simulate(cases, cells, vias, n, drive, nbits, tbit, tr):
    M = len(cases); N = len(cells)
    Lc = np.zeros((M, N, n, n)); Cc = np.zeros((M, N + 1, n, n)); eye = np.eye(n)
    for m, c in enumerate(cases):
        for k, (kind, gap) in enumerate(cells):
            L, C = line_mats(n, *pair_mats(kind, c["outer"], c["inner"], gap))
            Lc[m, k] = L * DZ; Cc[m, k] += C * DZ / 2; Cc[m, k + 1] += C * DZ / 2
        Cc[m, 0] += 1.0e-12 * eye; Cc[m, -1] += 0.5e-12 * eye
        for k in vias: Cc[m, min(k, N)] += CVIA * eye
    Linv = np.linalg.inv(Lc); Cinv = np.linalg.inv(Cc)
    Rs = np.array([c["Rs"] for c in cases])[:, None]; Cd = np.array([c["Cdie"] for c in cases])[:, None]
    Gt = np.array([0.0 if not c.get("Rtt") else 1.0 / c["Rtt"] for c in cases])[:, None]  # ODT to VDDQ/2 at the receiving die
    Rl = RAC * DZ; V = np.zeros((M, N + 1, n)); I = np.zeros((M, N, n)); Ip = np.zeros((M, n)); Vd = np.zeros((M, n)); Lpk = 1.5e-9
    steps = int(round(tbit / DT)); bits = np.array([[drive(m, l)[:nbits] for l in range(n)] for m in range(M)], float)
    out = np.empty((nbits * steps, M, n), np.float32); prev = np.zeros((M, n))
    for bi in range(nbits):
        cur = bits[:, :, bi]
        for s in range(steps):
            vs = (prev + (cur - prev) * min(1.0, s * DT / tr)) * VDD
            I = I + DT * np.einsum("mkij,mkj->mki", Linv, V[:, :-1] - V[:, 1:] - Rl * I)
            J = np.empty_like(V); J[:, 1:-1] = I[:, :-1] - I[:, 1:]
            J[:, 0] = (vs - V[:, 0]) / Rs - I[:, 0]; J[:, -1] = I[:, -1] - Ip
            V = V + DT * np.einsum("mkij,mkj->mki", Cinv, J)
            Ip = Ip + DT * (V[:, -1] - Vd) / Lpk; Vd = Vd + DT * (Ip - Gt * (Vd - VREF)) / Cd
            out[bi * steps + s] = V[:, -1]
        prev = cur
    return out, bits, steps
def judge(wave, bits, steps, delay_steps, ac=0.135):
    late = 0; hold = 9.0; hold_lo = -9.0; ov = 0.0; un = 0.0
    for bi in range(8, len(bits) - 1):
        seg = wave[bi * steps + delay_steps:(bi + 1) * steps + delay_steps]; b = bits[bi]
        ok = seg >= VREF + ac if b else seg <= VREF - ac
        if not ok.any(): return None
        f = int(np.argmax(ok)); late = max(late, f)
        if b: hold = min(hold, seg[f:].min()); ov = max(ov, float(seg.max()) - VDD)
        else: hold_lo = max(hold_lo, seg[f:].max()); un = max(un, -float(seg.min()))
    return dict(late=late * DT * 1e12, hi=hold, lo=hold_lo, ov=ov, un=un)


ACTUAL_ADDR_RON = (49.104594, 49.9, 50.701394)
ACTUAL_CLOCK_RON = (43.21204272, 43.912, 44.61722672)
ACTUAL_ADDR_CD = (0.25e-12, 0.8e-12)
ACTUAL_CLOCK_CD = (0.3e-12, 1.1e-12)
ACTUAL_WRITE_CD = (0.9e-12, 2.0e-12)
ACTUAL_CASE_CONTRACT = {'scope': 'Samsung K4B4G1646E-BYMA candidate static sensitivity, exact unchanged route inputs. Assumed package partition and CPU Ron/ramp; not full DQS/ODT/PVT/bench qualification.', 'nativeSha256': 'f7be92ecf61745f554e85f63db266dd3a9e926de6df664dfc36c6575909071fe', 'addrWriteRonOhm': (49.104594, 49.9, 50.701394), 'clockRonOhm': (43.21204272, 43.912, 44.61722672), 'readDramRonOhm': [40.0], 'staticWriteRttOhm': [120.0, 60.0], 'addrCdiePf': [0.25, 0.8], 'clockCdiePf': [0.3, 1.1], 'writeCdiePf': [0.9, 2.0], 'readCpuCdiePf': [2.5], 'stockSourceRampsPs': {'addr': 250, 'clock': 200, 'data': 150}, 'bitCounts': {'addr': 100, 'clock': 80, 'data': 120}, 'patterns': 'Unmodified stockselection and PRBS/aggressorpatterns; allstockvictims', 'packagePartition': 'Existing0.5pF receiverPCBnode plus1.5nH beforeCdie; primarywholeballcap minus0.5 is a declaredapproximation, not deembedding', 'DQSanalogWaveformCoverage': False, 'DQSscope': 'Stock onlyusesDQSrouteflight as DQtimingreference. CK43.912Ohm waveform cases do not implyDQSanalogcoverage.', 'dynamicODTtransitionModeled': False, 'temperatureScope': 'Ronendpoints deriveinitial1%+100ppm/60K resistorfactor only; notIOcalibration/PVT-guaranteedRon', 'readCpuCapPrimaryBoundEstablished': False, 'numericSlowSlewGuaranteeEstablished': False, 'wholeBallCapacitancePf': {'address': [0.75, 1.3], 'clock': [0.8, 1.6], 'DQ': [1.4, 2.5]}, 'capacitanceSource': 'Samsung K4B4G1646E Rev1.1 page42 Table45 DDR3L-800; minimum/maximum whole-ball loading. Model subtracts fixed0.5pF board receiver node; this is not calibrated package extraction.'}

if __name__ == "__main__":
    NB = int(os.environ.get("NB", 100))
    actual_case_results = []
    print("ACTUAL_MS_CASE_CONTRACT " + json.dumps(ACTUAL_CASE_CONTRACT, sort_keys=True), flush=True)
    data = lambda n: n.startswith(("DDR_D", "DDR_DQ"))
    ctrl = [n for n in routes if not data(n) and n not in ("DDR_CK", "DDR_CKn", "DDR_RESETn")]
    combos = list(itertools.product(OUTER, INNER))
    print("layer impedance (0.102 mm trace) and velocity:")
    for o in OUTER: z, se = single("ms", o, "thin"); print(f"  outer microstrip, prepreg {o}: {z:5.1f} ohm, {se / c0 * 1e9:.3f} ps/mm")
    for i in INNER: z, se = single("sl", "1080", i); print(f"  layer-4 stripline, {i} middle prepreg (core {INNER[i]['Hb']} mm below, {INNER[i]['Ht']} mm above): {z:5.1f} ohm, {se / c0 * 1e9:.3f} ps/mm")
    # ---- flight times and skew ----
    print("\nflight time ball to ball (ps): each layer at its own velocity, vias by their barrel and capacitance; spread inside the class and the largest distance from its clock / strobe")
    classes = {"ADDR/CTRL + CK": ctrl + ["DDR_CK", "DDR_CKn"]}
    for b, tag in (("0", [f"DDR_D{k}" for k in range(8)] + ["DDR_DQS0", "DDR_DQSn0", "DDR_DQM0"]), ("1", [f"DDR_D{k}" for k in range(8, 16)] + ["DDR_DQS1", "DDR_DQSn1", "DDR_DQM1"])): classes[f"byte {b}"] = [n for n in tag if n in routes]
    worst_skew = {}
    for cname, nets in classes.items():
        for o, i in combos:
            t = {n: flight(n, o, i) * 1e12 for n in nets}; lo, hi = min(t, key=t.get), max(t, key=t.get)
            ref = [n for n in nets if "CK" in n or "DQS" in n]; r = sum(t[n] for n in ref) / len(ref)
            worst_skew[cname] = max(worst_skew.get(cname, 0), max(abs(v - r) for v in t.values()))
            print(f"  {cname:15s} {o}/{i:5s}: {t[lo]:6.1f} ({lo}) .. {t[hi]:6.1f} ({hi}), spread {t[hi] - t[lo]:5.1f} ps, worst to its clock/strobe {max(abs(v - r) for v in t.values()):5.1f} ps")
            if os.environ.get("PER_NET") and (o, i) == combos[0]:
                print("    " + ", ".join(f"{n} {v:.1f}" for n, v in sorted(t.items(), key=lambda kv: kv[1])))
    if os.environ.get("SKEW_ONLY"): sys.exit(0)
    # ---- which address / command nets to simulate ----
    def score(n): return sum({0.1: 1.0, 0.2: 0.4, 0.3: 0.2}.get(g, 0.0) for _, g in cells_of_cached(n)[0])
    def mm(n, kind): return sum(1 for k, _ in cells_of_cached(n)[0] if k == kind) * DZ * 1e3
    picked = os.environ.get("NETS", "").split(",") if os.environ.get("NETS") else []
    if not picked:
        byscore = sorted(ctrl, key=score, reverse=True)
        picked = list(dict.fromkeys(byscore[:2] + [max(ctrl, key=lambda n: mm(n, "sl"))] + [max(ctrl, key=lambda n: min(mm(n, "sl"), mm(n, "ms")))] + [max(ctrl, key=lambda n: mm(n, "ms"))]))
    pats = {"against": lambda v: [1 - x for x in v], "with": lambda v: v, "random": None}
    cases = [dict(outer=o, inner=i, Rs=rs, Cdie=cd, pat=p) for (o, i), rs, cd, p in itertools.product(combos, ACTUAL_ADDR_RON, ACTUAL_ADDR_CD, pats)]
    vic = prbs7(0x55)
    def drive(m, l):
        if l == 1: return vic
        p = cases[m]["pat"]; return prbs7(0x13 + 7 * l) if p == "random" else pats[p](vic)
    verdict = {}
    print(f"\nADDR/CTRL, DDR3-800 (2.5 ns per bit), PRBS7 victim between two aggressors, {NB} bits, rise 250 ps. Levels at the memory ball, bit window from the clock's arrival.")
    for net in picked:
        cells, vias, per = cells_of_cached(net); tight = {g: sum(1 for _, q in cells if q == g) * DZ * 1e3 for g in GAPS}
        print(f"\n{net}: top {per['top']:.2f} + layer 4 {per['inner3']:.2f} + bottom {per['bottom']:.2f} mm, {len(vias)} vias; neighbour gap 0.1 mm for {tight[0.1]:.1f} mm, 0.2 for {tight[0.2]:.1f}, 0.3 for {tight[0.3]:.1f}, wider for {tight[0.408]:.1f}", flush=True)
        out, bits, steps = simulate(cases, cells, vias, 3, drive, NB, 2.5e-9, 250e-12)
        worst = {}
        for m, c in enumerate(cases):
            ck = (flight("DDR_CK", c["outer"], c["inner"]) + flight("DDR_CKn", c["outer"], c["inner"])) / 2
            r = judge(out[:, m, 1], bits[m, 1], steps, int(round(ck / DT)))
            good = r is not None and r["hi"] >= VREF + 0.09 and r["lo"] <= VREF - 0.09 and r["ov"] <= 0.4 and r["un"] <= 0.4 and r["late"] <= 2500 - 400
            actual_case_results.append(dict(phase="addr", net=net, case=c, passed=bool(good), metrics=r))
            key = (c["outer"], c["inner"], c["Rs"]); verdict[key] = verdict.get(key, True) and good
            w = worst.setdefault(key, dict(late=0, hi=9, lo=-9, ov=0, un=0, ok=True)); w["ok"] = w["ok"] and good
            if r: w.update(late=max(w["late"], r["late"]), hi=min(w["hi"], r["hi"]), lo=max(w["lo"], r["lo"]), ov=max(w["ov"], r["ov"]), un=max(w["un"], r["un"]))
        print("  prepreg/inner  Rs | AC135 reached after (<= 2100 ps) | holds high >= (0.765) | holds low <= (0.585) | over / under (<= 0.4 V) | worst of 6 cases (2 die loads x 3 aggressor patterns)")
        for (o, i, rs), w in worst.items():
            print(f"  {o}/{i:5s}  {rs:.9g} | {w['late']:5.0f} ps | {w['hi']:.3f} V | {w['lo']:.3f} V | {w['ov']:.3f} / {w['un']:.3f} V | {'OK' if w['ok'] else 'FAIL'}", flush=True)
    print("\nprocessor ADDR/CTRL output impedance settings that pass every simulated net and case, per build:")
    for o, i in combos: print(f"  outer {o}, {i} middle prepreg: " + (", ".join(f"{rs} ohm" for rs in ACTUAL_ADDR_RON if verdict[(o, i, rs)]) or "none"))
    # ---- CK / CKn: the pair as routed, complementary drive, 400 MHz ----
    cells, vias, per = cells_of_cached("DDR_CK")
    print(f"\nCK / CKn pair as routed (top {per['top']:.2f} mm, layer 4 {per['inner3']:.2f} mm, {len(vias)} vias), 400 MHz, complementary drive; differential level at the memory ball (DDR3L VIHdiff(AC) >= 0.27 V)")
    # CK is entirely on the outer copper. For the generic sweep, omit duplicate
    # inner assumptions. A specified supplier stack already has one combination.
    clock_builds = combos if stackup or per["inner3"] > 0 else [(o, "thin") for o in OUTER]
    ckc = [dict(outer=o, inner=i, Rs=rs, Cdie=cd, pat=None) for (o, i), rs, cd in itertools.product(clock_builds, ACTUAL_CLOCK_RON, ACTUAL_CLOCK_CD)]
    clk = [k % 2 for k in range(80)]
    o2, b2, s2 = simulate(ckc, [(k, 0.1) for k, _ in cells], vias, 2, lambda m, l: clk if l == 0 else [1 - x for x in clk], 80, 1.25e-9, 200e-12)
    ckok = True
    for m, c in enumerate(ckc):
        d = int(round(flight("DDR_CK", c["outer"], c["inner"]) / DT)); w = o2[:, m, 0] - o2[:, m, 1]
        seg = w[20 * s2 + d:78 * s2 + d]; ov = float(max(o2[20 * s2:, m, 0].max(), o2[20 * s2:, m, 1].max()) - VDD); un = float(-min(o2[20 * s2:, m, 0].min(), o2[20 * s2:, m, 1].min()))
        lat = 0; okall = True
        for bi in range(20, 78):
            sg = w[bi * s2 + d:(bi + 1) * s2 + d]; ok = sg >= 0.27 if clk[bi] else sg <= -0.27
            if not ok.any(): okall = False; break
            lat = max(lat, int(np.argmax(ok)))
        good = okall and ov <= 0.4 and un <= 0.4; ckok = ckok and good
        actual_case_results.append(dict(phase="clock", net="DDR_CK/DDR_CKn", case=c, passed=bool(good), metrics=dict(late=lat*DT*1e12, ov=ov, un=un)))
        print(f"  outer {c['outer']} Rs {c['Rs']}: differential peak {seg.max():.3f} / {seg.min():.3f} V, +-0.27 V reached after {lat * DT * 1e12:.0f} ps of each 1250 ps half period, single-ended over/under {ov:.3f}/{un:.3f} V {'OK' if good else 'FAIL'}")
    # ---- data bytes: DQ against its strobe, write (processor drives, memory ODT) and read (memory drives) ----
    # DDR3-800 data: 1.25 ns per bit, rise 150 ps; DDR3L DQ input levels VIH/VIL(AC160), DC90 (JESD79-3-1A).
    DQB = int(os.environ.get("DQ_BITS", 120)); dqok = True; dq_settings = {}
    # Run the specified supplier stack or the extremes of the generic outer prepreg sweep.
    builds = combos if stackup else [(o, i) for o in ("1080", "2116") for i in INNER]
    for byte, strobe in (("0", "DDR_DQS0"), ("1", "DDR_DQS1")):
        members = [n for n in routes if n.startswith("DDR_D") and not n.startswith("DDR_DQ") and n[5:].isdigit() and (int(n[5:]) // 8) == int(byte)] + [f"DDR_DQM{byte}"]
        victims = list(dict.fromkeys([max(members, key=score), max(members, key=lambda n: mm(n, "sl"))]))
        for net in victims:
            cells, vias, per = cells_of_cached(net)
            print(f"\nbyte {byte} {net}: top {per['top']:.2f} + layer 4 {per['inner3']:.2f} + bottom {per['bottom']:.2f} mm, {len(vias)} vias; DDR3-800 data, {DQB} bits", flush=True)
            for mode in ("write", "read"):
                drives = ACTUAL_ADDR_RON if mode == "write" else (40.0,)
                odts = (120.0, 60.0) if mode == "write" else (None,)
                caps = ACTUAL_WRITE_CD if mode == "write" else (2.5e-12,)
                dcases = [dict(outer=o, inner=i, Rs=rs, Cdie=cd, Rtt=rtt, pat=p)
                          for (o, i), rs, rtt, cd, p in itertools.product(builds, drives, odts, caps, ("against", "random"))]
                cl = cells if mode == "write" else cells[::-1]
                vl = vias if mode == "write" else [len(cells) - k for k in vias]
                def ddrive(m, l):
                    if l == 1: return vic
                    p = dcases[m]["pat"]; return prbs7(0x13 + 7 * l) if p == "random" else pats[p](vic)
                out, bits, steps = simulate(dcases, cl, vl, 3, ddrive, DQB, 1.25e-9, 150e-12)
                worst = {}
                for m, c in enumerate(dcases):
                    dq = flight(strobe, c["outer"], c["inner"])
                    r = judge(out[:, m, 1], bits[m, 1], steps, int(round(dq / DT)), ac=0.160)
                    good = r is not None and r["hi"] >= VREF + 0.09 and r["lo"] <= VREF - 0.09 and r["ov"] <= 0.4 and r["un"] <= 0.4 and r["late"] <= 1250 - 250
                    actual_case_results.append(dict(phase=mode, net=net, case=c, passed=bool(good), metrics=r))
                    key = (mode, c["Rs"], c["Rtt"]); w = worst.setdefault(key, dict(late=0, hi=9, lo=-9, ov=0, un=0, ok=True)); w["ok"] = w["ok"] and good
                    if r: w.update(late=max(w["late"], r["late"]), hi=min(w["hi"], r["hi"]), lo=max(w["lo"], r["lo"]), ov=max(w["ov"], r["ov"]), un=max(w["un"], r["un"]))
                print(f"  {mode}: drive  ODT | AC160 reached after (<= 1000 ps) | holds high | holds low | over / under | worst of {len(builds)} builds x 2 aggressor patterns")
                for (md, rs, rtt), w in worst.items():
                    dq_settings[(md, rs, rtt)] = dq_settings.get((md, rs, rtt), True) and w["ok"]
                    print(f"  {md:5s}  {rs:.9g}  {str(rtt or 'off'):>4s} | {w['late']:5.0f} ps | {w['hi']:.3f} V | {w['lo']:.3f} V | {w['ov']:.3f} / {w['un']:.3f} V | {'OK' if w['ok'] else 'FAIL'}", flush=True)
    write_ok = [k for k, v in dq_settings.items() if k[0] == "write" and v]; read_ok = [k for k, v in dq_settings.items() if k[0] == "read" and v]
    dqok = bool(write_ok) and bool(read_ok)
    print("\ndata settings that pass every simulated net and build: write " + (", ".join(f"{rs} ohm / ODT {rtt or 'off'}" for _, rs, rtt in write_ok) or "none") + "; read " + (", ".join(f"memory {rs} ohm" for _, rs, _ in read_ok) or "none"))
    allok = all(verdict.values()) and ckok and all(dq_settings.values())
    print("\nRESULT: " + ("PASS" if allok else "FAIL") + " - drive settings that pass on every build: " + (", ".join(f"{rs} ohm" for rs in ACTUAL_ADDR_RON if all(verdict[(o, i, rs)] for o, i in combos)) or "none")
          + "; worst flight-time skew to clock/strobe: " + ", ".join(f"{k} {v:.1f} ps" for k, v in worst_skew.items()))

    print("ACTUAL_MS_CASE_RESULTS " + json.dumps(dict(allRequestedStaticCasesPass=bool(allok), hardwareTested=False, DQSanalogWaveformCoverage=False, cases=actual_case_results), default=float, sort_keys=True), flush=True)
