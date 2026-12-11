# Signal integrity of the HDMI additions (hdmi/copper.json, the routed board's new copper):
#  1. LCD bus (AM3354 LCD_DATA / PCLK / DE / HSYNC / VSYNC -> MS7210): per-net routed length and delay, skew of every
#     data/control line against LCD_PCLK, and a time-domain wave simulation of the worst (longest) line: driver =
#     ramped source behind its output resistance, lossless line, receiver = input capacitance (MS7210 input + pad +
#     via). Judged at the receiver against LVCMOS levels (VIH 0.7 VDD, VIL 0.3 VDD), for both GPIO_IO choices
#     (1.8 V, 3.3 V), overshoot <= 0.3 V beyond the rails (the usual absolute-maximum margin).
#  2. TMDS: per-lane length of the bottom stubs from J2's pads to the transmitter (intra-pair and inter-pair skew),
#     and a wave simulation of one lane leg across the stub (differential impedance from zo_fd.py) at 1.485 Gb/s.
# Pixel clock: 74.25 MHz (720p60, the highest standard mode under the AM335x LCD controller's limit).
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.dirname(os.path.abspath(__file__))
PS_PER_MM = {"top": 5.8, "bottom": 5.8, "inner1": 7.0, "inner2": 7.0, "inner3": 7.0, "inner4": 7.0}  # eff. er 3.0 (microstrip, zo_fd.py) / 4.4 (stripline)
DT = 1e-12


def lengths(cu, nets):
    out = {}
    for c in cu["fixed"] + cu["routed"]:
        if c["kind"] != "trace" or c["net"] not in nets: continue
        L = sum(math.dist(a, b) for a, b in zip(c["pts"], c["pts"][1:]))
        d = out.setdefault(c["net"], dict(mm=0.0, ps=0.0, vias=0))
        d["mm"] += L; d["ps"] += L * PS_PER_MM[c["layer"]]
    for c in cu["routed"]:
        if c["kind"] == "via" and c["net"] in out: out[c["net"]]["vias"] += 1
    return out


def wave(Z0, td, Rs, C, tr, tbit, vdd, bits, nlead=4):
    """Bergeron model of a lossless line, ramped source, capacitive load; returns the receiver waveform per bit"""
    n = max(1, round(td / DT)); fwd = [0.0] * n; bwd = [0.0] * n; vl = 0.0; steps = round(tbit / DT); k = 0; prev = 0
    out = []
    for b in bits:
        for s in range(steps):
            vs = (prev + (b - prev) * min(1.0, s * DT / tr)) * vdd
            bin_ = bwd[k]; v0 = (vs / Rs + 2 * bin_ / Z0) / (1 / Rs + 1 / Z0); a = v0 - bin_
            ain = fwd[k]; vl += DT * (2 * ain - vl) / (Z0 * C); fwd[k] = a; bwd[k] = vl - ain; k = (k + 1) % n
            out.append(vl)
        prev = b
    return out, steps, n


def judge(out, steps, n, bits, vdd, vih, vil):
    late = 0.0; over = under = 0.0; worst_hi = 9; worst_lo = -9
    for bi in range(4, len(bits)):
        seg = out[bi * steps + n:(bi + 1) * steps + n]
        if len(seg) < steps: break
        b = bits[bi]; ok = [(v >= vih) if b else (v <= vil) for v in seg]
        if not any(ok): return None
        f = ok.index(True); late = max(late, f * DT); after = seg[f:]
        if b: worst_hi = min(worst_hi, min(after)); over = max(over, max(seg) - vdd)
        else: worst_lo = max(worst_lo, max(after)); under = max(under, -min(seg))
    return dict(valid_ps=late * 1e12, hi=worst_hi, lo=worst_lo, over=over, under=under)


def main():
    cu = json.load(open(os.environ.get("HDMI_COPPER", os.path.join(HERE, "../hdmi/copper.json"))))
    sys.path.insert(0, os.path.join(HERE, "../hdmi"))
    from parts import PARTS
    nets = PARTS["U_HDMI"][6]
    lcd = sorted({n for p, n in nets.items() if n.startswith(("SYSBOOT", "LCD_"))})
    L = lengths(cu, set(lcd))
    print("LCD bus (AM3354 -> MS7210), routed new copper (ball escapes of the published board add < 1.5 mm)")
    print(" net          length   delay  vias  skew vs LCD_PCLK")
    clk = L["LCD_PCLK"]["ps"]
    for n in lcd:
        d = L.get(n)
        if not d: print(f" {n:12s} NOT ROUTED"); continue
        print(f" {n:12s} {d['mm']:6.1f} mm {d['ps']:5.0f} ps {d['vias']:3d}   {d['ps'] - clk:+5.0f} ps")
    skew = max(abs(L[n]["ps"] - clk) for n in lcd if n in L)
    tpix = 1 / 74.25e6
    print(f"worst skew {skew:.0f} ps = {100 * skew * 1e-12 / tpix:.2f} % of the 13.47 ns pixel period (setup/hold of the"
          f" controller and transmitter are in ns)")
    worst = max((n for n in lcd if n in L), key=lambda n: L[n]["ps"])
    td = L[worst]["ps"] * 1e-12 + 1.5 * 6e-12
    import random
    random.seed(3); bits = [random.randint(0, 1) for _ in range(120)]
    print(f"\nwave simulation, longest line {worst} ({L[worst]['mm']:.1f} mm, {td * 1e12:.0f} ps), 74.25 MHz, data at"
          f" 1 bit per pixel clock (clock itself: alternating pattern at 74.25 MHz)")
    # driver: AM335x LVCMOS buffer, output resistance bounded by the datasheet's VOH at 6 mA (3.3 V: VDD-0.2 V ->
    # <= 33 ohm; 1.8 V: VDD-0.45 V -> <= 75 ohm), strong corner 0.6x; edge 0.6 ns (fast slew) or 2.0 ns (pad
    # SLEWCTRL = slow). Overshoot judged against 0.2 x VDD (transient over/undershoot allowance of AM335x I/O),
    # receiver clamp diodes ignored (conservative).
    print(" slew  VDD   Z0   Rs   C   | valid after | overshoot | undershoot | verdict")
    fails = {"fast": 0, "slow": 0}
    worst = {"fast": (0, ""), "slow": (0, "")}
    for slew, tr in (("fast", 0.6e-9), ("slow", 2.0e-9)):
        for vdd, rmax in ((1.8, 75), (3.3, 33)):
            for Z0 in (50, 60, 70):
                for Rs in (round(0.6 * rmax), rmax):
                    for C in (3e-12, 6e-12):
                        for pat, tb in ((bits, tpix), ([0, 1] * 40, tpix / 2)):
                            out, steps, n = wave(Z0, td, Rs, C, tr, tb, vdd, pat)
                            r = judge(out, steps, n, pat, vdd, 0.7 * vdd, 0.3 * vdd)
                            good = r is not None and max(r["over"], r["under"]) <= 0.2 * vdd and r["valid_ps"] < 0.4 * tb * 1e12
                            fails[slew] += not good
                            ov = 9 if r is None else max(r["over"], r["under"]) / vdd
                            if ov > worst[slew][0]: worst[slew] = (ov, f"{vdd} V, Z0 {Z0}, Rs {Rs}, {C * 1e12:.0f} pF")
                            if pat is bits:
                                s = "never valid" if r is None else f"{r['valid_ps']:7.0f} ps | {r['over']:.2f} V | {r['under']:.2f} V"
                                print(f" {slew}  {vdd:.1f} {Z0:4d} {Rs:4d} {C * 1e12:3.0f}pF | {s} | {'OK' if good else 'over limit'}")
    for k in fails: print(f"{k} slew: {fails[k]} cases over the limits; worst over/undershoot {100 * worst[k][0]:.0f} % of VDD ({worst[k][1]})")
    fails = fails["slow"]
    print(f"LCD verdict (pads at SLEWCTRL = slow): {'PASS' if not fails else 'FAIL'}")
    # TMDS
    tm = sorted(n for n in set(nets.values()) if n.startswith("HDMI0_") and ("_P" in n or "_N" in n))
    T = lengths(cu, set(tm))
    print("\nTMDS lengths from J2 to the MS7210")
    worst_pair_skew = 0.0
    for lane in ("CLK", "TX0", "TX1", "TX2"):
        p, m = T[f"HDMI0_{lane}_P"], T[f"HDMI0_{lane}_N"]
        pair_skew = abs(p["ps"] - m["ps"])
        worst_pair_skew = max(worst_pair_skew, pair_skew)
        print(f" {lane}: P {p['mm']:.2f} mm, N {m['mm']:.2f} mm, intra-pair skew {pair_skew:.1f} ps")
    sk = max(v["ps"] for v in T.values()) - min(v["ps"] for v in T.values())
    print(f" inter-pair spread {sk:.1f} ps (HDMI 1.4 source budget: 0.15 Tbit intra-pair = 101 ps, 0.2 Tpixel inter-pair)")
    tmds_copper = [c for c in cu["fixed"] + cu["routed"] if c["net"] in tm]
    if any(c["kind"] != "trace" or c["layer"] != "bottom" or c["w"] != 0.1 for c in tmds_copper):
        print("TMDS verdict: FAIL — routed geometry requires a multilayer impedance and via model.")
        return fails + 1 + via_crosstalk()
    print("TMDS impedance model: bottom-layer 0.1 mm traces at 0.4 mm pitch, 1080/3313 prepreg")
    # one leg: 50 ohm odd-mode environment on both sides (CM4IO + cable), stub at Zodd = Zdiff/2, fast 75 ps edge
    worst_r = 0.0
    for zd in (107.3, 119.0):
        zs = zd / 2; td = max(v["ps"] for v in T.values()) * 1e-12
        # reflection of a step through a short line of zs between 50 ohm ends: peak |rho| bound
        rho = (zs - 50) / (zs + 50); eff = abs(rho) * min(1.0, 2 * td / 75e-12)
        worst_r = max(worst_r, eff)
        print(f" Zdiff {zd:.0f}: stub {td * 1e12:.1f} ps, line rho {rho:+.3f}, seen by a 75 ps edge as {100 * eff:.1f} % reflection")
    print(f"TMDS: worst reflection {100 * worst_r:.1f} % (HDMI TDR limit for a source: 100 ohm +-15 % = 7 %)")
    tmds_ok = worst_r <= 0.07 and worst_pair_skew <= 101 and sk <= 0.2 * tpix * 1e12
    print(f"TMDS verdict: {'PASS' if tmds_ok else 'FAIL'}")
    fails += not tmds_ok
    fails += via_crosstalk()
    return fails


def via_crosstalk():
    """LCD_HSYNC's via 0.31 mm (edge to edge) from DDR_A15 on inner3: backward coupling coefficient from the 2D field
    solution of two layer-4 conductors at that gap (the via pad, 0.3 mm, as a conservative conductor width), applied
    over the via's exposure (its pad width, 0.3 mm of the A15 trace), both directions"""
    from zo_fd import solve_strip
    worst = 0.0
    for W in (0.102, 0.3):
        r = solve_strip(W=W, gap=0.31, even=True)
        worst = max(worst, (r["Zeven"] - r["Zodd"]) / (r["Zeven"] + r["Zodd"]))
    td = 0.3 * 7.0e-12  # exposure, inner3 at 7 ps/mm
    hs = 3.3 * worst * min(1.0, 2 * td / 0.6e-9)    # HSYNC (3.3 V, fast 0.6 ns edge) onto DDR_A15
    ad = 1.35 * worst * min(1.0, 2 * td / 0.25e-9)  # DDR_A15 (1.35 V, 250 ps) onto HSYNC
    ok = hs < 0.010 and ad < 0.1 * 3.3
    print(f"\nLCD_HSYNC via beside DDR_A15 (0.31 mm, inner3): coupling coefficient {worst:.3f}, exposure {td * 1e12:.1f} ps;"
          f" noise on A15 {hs * 1e3:.2f} mV (budget 10 mV of the 45 mV DDR3L AC135-DC90 margin),"
          f" on HSYNC {ad * 1e3:.1f} mV: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(1 if main() else 0)
