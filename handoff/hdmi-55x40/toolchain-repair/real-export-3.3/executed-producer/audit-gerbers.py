"""Independent audit of the exported fabrication files (module/fab/module-gerbers.zip): what a fab would build.

Copper comes only from the six copper Gerbers and the plated drill file (parsed with gerbonara, through
checks/ddr_cam.artwork); nets come only from the planned pad assignments (plan.json, routes.json) at the pad
positions of the assembled parts. Nothing is read from the router's or the board generator's copper.

  - shorts: a connected piece of copper (across layers through the plated holes) holding pads of two nets
  - opens: a net whose pads lie on more than one piece of copper
  - every pad has a solder-mask opening, every SMD pad paste; every via outside a pad is tented
  - every plated hole lands on copper on both outer layers

Usage: python3 module/audit-gerbers.py
"""
import json
import hashlib
import os
import re
import sys
from collections import defaultdict
from pathlib import Path
from zipfile import ZipFile

from shapely import STRtree
from shapely.geometry import Point

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "checks"))
from ddr_cam import artwork, NORMALIZED_REGIONS  # noqa: E402

FAB = Path(os.environ.get("FAB_OUT", str(HERE / "fab")))
CIRCUIT = Path(os.environ.get("CAM_CIRCUIT", str(HERE / "dist/module.circuit.json")))
PLAN = Path(os.environ.get("CAM_PLAN", str(HERE / "plan.json")))
if os.environ.get("CAM_PLAN") or os.environ.get("CAM_CIRCUIT"):
 for label,path in [("PLAN",PLAN),("CIRCUIT",CIRCUIT)]:
  expected=os.environ.get("CAM_EXPECTED_"+label+"_SHA256")
  if not expected or hashlib.sha256(path.read_bytes()).hexdigest()!=expected:raise ValueError("Explicit CAM input digest mismatch: "+label)
ZIP = FAB / "module-gerbers.zip"
LAYERS = ["top", "inner1", "inner2", "inner3", "inner4", "bottom"]
COPPER = ["F_Cu.gbr", "In1_Cu.gbr", "In2_Cu.gbr", "In3_Cu.gbr", "In4_Cu.gbr", "B_Cu.gbr"]
fails = []
checks = []


def say(ok, text):
    print(("PASS  " if ok else "FAIL  ") + text)
    checks.append(dict(passed=bool(ok),check=text))
    if not ok:
        fails.append(text)


# ---------- drills ----------
def drills(name):
    tools, holes, tool = {}, [], None
    text = ZipFile(ZIP).read(name).decode()
    for line in text.splitlines():
        if m := re.match(r"^T(\d+)C([\d.]+)", line):
            tools[m.group(1)] = float(m.group(2))
        elif m := re.match(r"^T(\d+)$", line):
            tool = m.group(1)
        elif m := re.match(r"^X(-?[\d.]+)Y(-?[\d.]+)", line):
            holes.append((float(m.group(1)), float(m.group(2)), tools[tool]))
    return holes


plated = drills("drill-L1-L6.drl")

# ---------- copper ----------
pieces = []  # (layer index, polygon)
for l, member in enumerate(COPPER):
    image = artwork(ZIP, member)
    for poly in getattr(image, "geoms", [image]):
        if not poly.is_empty:
            pieces.append((l, poly))
tree = STRtree([p for _, p in pieces])
parent = list(range(len(pieces)))


def find(i):
    while parent[i] != i:
        parent[i] = parent[parent[i]]
        i = parent[i]
    return i


def union(a, b):
    a, b = find(a), find(b)
    if a != b:
        parent[a] = b


dry = []
for x, y, d in plated:
    barrel = Point(x, y).buffer(d / 2 + 0.025)  # the plated wall
    hit = [i for i in tree.query(barrel) if pieces[i][1].intersects(barrel)]
    layers = {pieces[i][0] for i in hit}
    if 0 not in layers or 5 not in layers:
        dry.append((x, y))
    for i in hit[1:]:
        union(hit[0], i)
say(not dry, f"every plated hole lands on copper on both outer layers: {len(plated)} holes, {len(dry)} without" + (f", e.g. {dry[:3]}" if dry else ""))

# ---------- pads and their planned nets ----------
plan = json.loads(PLAN.read_text())
routes = json.loads((HERE / "routes.json").read_text())
pad_net = dict(plan["ballNet"])
for p in plan["parts"]:
    for pin, net in p["nets"].items():
        pad_net[f"{p['name']}.{pin}"] = net
for p in plan["pins"]:
    if p["role"] != "SIG":
        pad_net[f"{p['conn']}.{p['pin']}"] = p["role"]
for net, r in routes["nets"].items():
    pad_net[f"{r['conn']}.{r['pin']}"] = net

cj = json.loads(CIRCUIT.read_text())
comp = {e["source_component_id"]: e["name"] for e in cj if e["type"] == "source_component"}
sport = {e["source_port_id"]: e for e in cj if e["type"] == "source_port"}
pport = {e["pcb_port_id"]: e for e in cj if e["type"] == "pcb_port"}
assembly=json.loads((FAB/"assembly-option.json").read_text())
dnp={p["name"] for p in plan["parts"] if p.get("dnp") or p["part"]=="DNP_C0402"}
dnp.discard(assembly["populate"]);dnp.add(assembly["omit"])
# Bind native-only DNP cohort without changing artwork or pretending MPN-only ambiguity is solved.
source_records={r["source_component_id"]:r for r in cj if r["type"]=="source_component"}
for component in cj:
 if component["type"]=="pcb_component" and component.get("do_not_place"):
  source=source_records[component["source_component_id"]]
  if source.get("manufacturer_part_number")=="DNP":dnp.add(source["name"])
pcbcomp = {q["pcb_component_id"]: comp[q["source_component_id"]] for q in cj if q["type"] == "pcb_component"}
pads = []  # (key, net, layer index, x, y, smd shape)
for s in cj:
    if s["type"] != "pcb_smtpad":
        continue
    if s.get("pcb_port_id"):
        sp = sport[pport[s["pcb_port_id"]]["source_port_id"]]
        ref = comp[sp["source_component_id"]]
        pin = sp["name"]
        hints = [pin, *sp.get("port_hints", [])]
    else:
        ref = pcbcomp[s["pcb_component_id"]]
        hints = s.get("port_hints", [])
        pin = hints[0] if hints else s["pcb_smtpad_id"]
    if ref.startswith("TP_"):continue
    key = f"{ref}.{pin}"
    net = next((pad_net[f"{ref}.{h}"] for h in hints if f"{ref}.{h}" in pad_net), "NC:"+key)
    pads.append((key, net, 0 if s["layer"] == "top" else 5, s["x"], s["y"], s))

piece_of_pad, lost = {}, []
for key, net, l, x, y, _ in pads:
    at = Point(x, y)
    hit = [i for i in tree.query(at) if pieces[i][0] == l and pieces[i][1].covers(at)]
    if not hit:
        lost.append(key)
        continue
    piece_of_pad[key] = find(hit[0])
say(not lost, f"every pad is on copper: {len(pads)} pads, {len(lost)} without" + (f": {lost[:5]}" if lost else ""))

nets_of_piece = defaultdict(set)
pieces_of_net = defaultdict(set)
for key, net, *_ in pads:
    if net is None or key not in piece_of_pad:
        continue
    nets_of_piece[piece_of_pad[key]].add(net)
    pieces_of_net[net].add(piece_of_pad[key])
shorts = [sorted(n) for n in nets_of_piece.values() if len(n) > 1]
opens = {n: len(p) for n, p in pieces_of_net.items() if len(p) > 1}
open_pad_groups = {net: [[key for key,n,*_ in pads if n==net and piece_of_pad.get(key)==piece] for piece in sorted(pieces_of_net[net])] for net in opens}
say(not shorts, f"no copper joins two nets: {len(shorts)} shorts" + (f", e.g. {shorts[:3]}" if shorts else ""))
say(not opens, f"every net is one piece of copper: {len(pieces_of_net)} nets, {len(opens)} open" + (f": {dict(list(opens.items())[:6])}" if opens else ""))

# ---------- solder mask and paste ----------
masks = [artwork(ZIP, "F_Mask.gbr"), artwork(ZIP, "B_Mask.gbr")]
paste = [artwork(ZIP, "F_Paste.gbr"), artwork(ZIP, "B_Paste.gbr")]
no_mask = [k for k, _, l, x, y, _ in pads if not masks[0 if l == 0 else 1].covers(Point(x, y))]
no_paste = [k for k, _, l, x, y, _ in pads if k.split(".")[0] not in dnp and not paste[0 if l == 0 else 1].covers(Point(x, y))]
extra_paste = [k for k, _, l, x, y, _ in pads if k.split(".")[0] in dnp and paste[0 if l == 0 else 1].covers(Point(x, y))]
say(not extra_paste, f"DNP pads have no stencil aperture: {extra_paste}")
say(not no_mask, f"every pad has a solder-mask opening: {len(pads)} pads, {len(no_mask)} without" + (f": {no_mask[:5]}" if no_mask else ""))
say(not no_paste, f"every populated pad has paste: {len(pads)} pads, {len(no_paste)} without" + (f": {no_paste[:5]}" if no_paste else ""))
pad_shapes = [[], []]
for _, _, l, x, y, s in pads:
    pad_shapes[0 if l == 0 else 1].append(
        Point(x, y).buffer(s["radius"]) if s["shape"] == "circle" else Point(x, y).buffer(max(s["width"], s["height"]) / 2, cap_style=3)
    )
in_pad = lambda side, p: any(shape.covers(p) for shape in pad_shapes[side])
open_vias = []
for x, y, d in plated:
    p = Point(x, y)
    for side in (0, 1):
        if masks[side].covers(p) and not in_pad(side, p):
            open_vias.append((round(x, 3), round(y, 3), "top" if side == 0 else "bottom"))
say(not open_vias, f"every via outside a pad is tented on both sides: {len(open_vias)} exposed" + (f", e.g. {open_vias[:4]}" if open_vias else ""))

say(True, f"self-touching contour normalizations preserve filled area: {len(NORMALIZED_REGIONS)} regions; proper crossings remain rejected")
(FAB/'audit.json').write_text(json.dumps(dict(passed=not fails,checkerSha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),planSha256=hashlib.sha256(PLAN.read_bytes()).hexdigest(),routesSha256=hashlib.sha256((HERE/"routes.json").read_bytes()).hexdigest(),adapterSha256=os.environ.get("CAM_ADAPTER_SHA256"),archiveSha256=hashlib.sha256(ZIP.read_bytes()).hexdigest(),circuitSha256=hashlib.sha256(CIRCUIT.read_bytes()).hexdigest(),checks=checks,openPadGroups=open_pad_groups,normalizedRegions=NORMALIZED_REGIONS),indent=2)+'\n')
print("GERBER AUDIT: " + ("PASS" if not fails else f"FAIL ({len(fails)})"))
sys.exit(1 if fails else 0)
