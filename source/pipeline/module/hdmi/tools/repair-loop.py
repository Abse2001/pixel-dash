# chained geometric repair: best copper -> drop nets in real overlaps -> 3 seeds -> keep best; repeat
import subprocess, json, os, sys, re
S = os.environ.get('WORK', '.')  # where the run files go
T = os.path.dirname(os.path.abspath(__file__))
POWER=("GND","VIN_5V","VDD_3V3","GPIO_IO","HDMI_1V2","CM4_","VDDS","PMIC")
def run(cmd, env=None):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True, env={**os.environ, **(env or {})}).stdout
def score(f):
    o = run(f"python3 {T}/overlap-probe.py {f}").strip().splitlines()
    fs = [l for l in run(f"python3 {T}/spacing-probe.py {f}").splitlines() if l.startswith("(")]
    dd = int(re.search(r"violations: (\d+)", run(f"python3 {T}/ddr-probe.py {f}")).group(1))
    cu = json.load(open(f)); fails = cu.get("fails", [])
    nets = set()
    for l in o:
        a, b = l.split()[0], l.split()[3]
        for n in (a, b):
            if not n.startswith(POWER): nets.add(n)
        if a.startswith(POWER) and b.startswith(POWER): nets.add(a)
    for l in fs:
        t = eval(l); nets.add(t[1])
    for x in fails: nets.add(x.split(":")[0])
    return 100 * len(fails) + len(o) + len(fs) + 50 * dd, nets, (len(fails), len(o), len(fs), dd)
best = sys.argv[1]; it0 = int(sys.argv[2]) if len(sys.argv) > 2 else 0
sc, nets, det = score(best); print("start", best, sc, det, sorted(nets), flush=True)
for it in range(it0, it0 + 12):
    if sc == 0: break
    keep = f"{S}/lp_keep_{it}.json"
    d = json.load(open(best)); d["conflicts"] = []; d["fails"] = []; json.dump(d, open(keep, "w"))
    extra = json.dumps([n + ":x" for n in sorted(nets)])
    dl = run(f"python3 {T}/mkdrop.py {keep} '{extra}'").splitlines()
    procs = []
    for s in range(3):
        seed = 1000 + it * 10 + s; out = f"{S}/lp_{it}_{s}.json"
        env = dict(KEEP_COPPER=keep, DROP=dl[0], ONLY_TASKS=dl[1], SEED=str(seed), ITERS="25", PLANE_ROUTE="1", COPPER_OUT=out)
        procs.append((out, subprocess.Popen(f"timeout 3000 python3 negotiate.py ../../../../index.circuit.json > {out}.log 2>&1", shell=True, env={**os.environ, **env})))
    res = []
    for out, p in procs:
        p.wait()
        if os.path.exists(out): res.append((score(out), out))
    res.sort(key=lambda r: r[0][0])
    (nsc, nnets, ndet), nout = res[0]
    print(f"it {it}: best {nout} score {nsc} {ndet} nets {sorted(nnets)}", flush=True)
    if nsc <= sc:
        best, sc, nets = nout, nsc, nnets
    else:
        nets = nets | nnets  # widen the drop set when no seed improved
print("final", best, sc, flush=True)
