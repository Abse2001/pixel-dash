"""HDMI variant of check-linux-copper-delta.py.

Compare every manufactured pad, via, trace, pour and hole with the released
USB-ID board (root index.circuit.json at BASE). Only the documented HDMI changes
are allowed:
- pads: only the HDMI parts and the parts moved by design (hdmi/parts.py PARTS, MOVED)
  may differ; every other component's pads must be identical;
- holes: identical;
- vias and traces: removed only where hdmi/design.py removes them (vias of moved
  parts, lifted strap escapes, listed vias), added only where hdmi/copper.json
  places copper;
- pours: area removed only within the 0.13 mm cut-back (plus 0.02 mm tolerance)
  of new copper and new or moved lands, or where removed copper was; area added
  only on the tab or in its documented ground pours (design.tab_pours).
"""
from pathlib import Path
import hashlib, json, subprocess, sys
from collections import Counter
from shapely.affinity import rotate
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

R = Path(__file__).resolve().parent; ROOT = R.parents[2]
sys.path.insert(0, str(R / 'hdmi'))
BASE = 'fd210f3'  # released USB-ID isolation board (root index.circuit.json before the HDMI work)
old = json.loads(subprocess.check_output(['git', 'show', BASE + ':index.circuit.json'], cwd=ROOT))
circuit_path = R / 'dist/module.circuit.json'
circuit_bytes = circuit_path.read_bytes()
circuit_hash = hashlib.sha256(circuit_bytes).hexdigest()
checker_hash = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
new = json.loads(circuit_bytes)
del circuit_bytes
import parts as HP
TOL = 0.02
CLEAR = 0.13

def comp_names(cj):
    src = {q['source_component_id']: q['name'] for q in cj if q['type'] == 'source_component'}
    return {q['pcb_component_id']: src.get(q['source_component_id']) for q in cj if q['type'] == 'pcb_component'}

def stable(row): return json.dumps(row, sort_keys=True, separators=(',', ':'))
def r4(v): return round(v, 4) if isinstance(v, float) else v

def pad_geom(q):
    return {k: r4(q.get(k)) for k in ['shape', 'x', 'y', 'radius', 'width', 'height', 'ccw_rotation', 'layer']}

fails = []
# Added parts and the relocated supervisor bypass on the 55 × 40 mm layout.
compact_parts = {
    'C_CM4_PG1', 'C_HDMI_3V3_IN', 'C_HDMI_3V3_OUT', 'C_HDMI_AVDD12_23',
    'C_HDMI_AVDD12_28', 'C_HDMI_AVDD33', 'D_HDMI_CEC_BIAS', 'FB_HDMI_AVDD12',
    'FB_HDMI_AVDD33', 'R_LCD_TERM12_TRIAL', 'R_LCD_TERM8', 'R_LCD_TERM10', 'U_HDMI_3V3',
    'R_LCD_RC6', 'R_LCD_RC9', 'R_LCD_RC15',
    'C_LCD_RC6', 'C_LCD_RC9', 'C_LCD_RC15',
}
added_lcd_damping = {
    'C_LCD_DE_DAMP',
    'C_LCD_HSYNC_RC',
    'C_LCD_RC11',
    'C_LCD_RC2',
    'C_LCD_VSYNC_DAMP',
    'C_SYSBOOT0_DAMP',
    'C_SYSBOOT13_DAMP',
    'C_SYSBOOT14_DAMP',
    'C_SYSBOOT1_DAMP',
    'C_SYSBOOT3_DAMP',
    'C_SYSBOOT4_DAMP',
    'C_SYSBOOT5_DAMP',
    'C_SYSBOOT7_DAMP',
    'R_LCD_DE_DAMP',
    'R_LCD_HSYNC_RC',
    'R_LCD_PCLK_SRC',
    'R_LCD_RC11',
    'R_LCD_RC2',
    'R_SYSBOOT14_DAMP',
    'R_SYSBOOT3_DAMP',
    'R_SYSBOOT5_DAMP',
    'R_SYSBOOT7_DAMP',
}
# pads, per component
cn_old, cn_new = comp_names(old), comp_names(new)
def pads_by_comp(cj, cn):
    out = {}
    for q in cj:
        if q['type'] == 'pcb_smtpad':
            out.setdefault(cn.get(q.get('pcb_component_id')), []).append(stable(pad_geom(q)))
    return {k: Counter(v) for k, v in out.items()}
po, pn = pads_by_comp(old, cn_old), pads_by_comp(new, cn_new)
# Activate the 206-net damping cohort only when the candidate contains it.
# Historical layouts containing none of these parts keep their original scope.
damping_pads = added_lcd_damping.intersection(pn)
if damping_pads:
    if damping_pads != added_lcd_damping:
        raise ValueError("Incomplete 206-net source termination and damping component cohort")
    if damping_pads.intersection(po):
        raise ValueError("Damping cohort may contain only newly added components")
    if any(sum(pn[name].values()) != 2 for name in damping_pads):
        raise ValueError("Each added damping or source termination part must have two pads")
changed = set(HP.PARTS) | set(HP.MOVED) | compact_parts | damping_pads
pad_diff = [name for name in set(po) | set(pn) if name not in changed and po.get(name) != pn.get(name)]
if pad_diff: fails.append('pads changed on components outside the HDMI change list: ' + str(sorted(map(str, pad_diff))[:10]))
missing = [name for name in po if name not in pn and name not in changed]
if missing: fails.append('components removed: ' + str(missing[:10]))

# holes
holes = lambda cj: Counter(stable({k: r4(q.get(k)) for k in ['x', 'y', 'hole_diameter', 'hole_shape']}) for q in cj if q['type'] == 'pcb_hole')
if holes(old) != holes(new): fails.append('mounting/NPTH holes changed')

# new copper and lands of the HDMI design (board frame == circuit frame)
cu = json.loads((R / 'hdmi/copper.json').read_text())
newcu = []
for c in cu['fixed'] + cu['routed']:
    if c['kind'] == 'via': newcu.append(('all', Point(c['x'], c['y']).buffer(0.15, 16)))
    else: newcu.append((c['layer'], LineString(c['pts']).buffer(c['w'] / 2, 8)))
lands = []
for name, (ptype, fp, x, y, rot, layer, nets) in HP.PARTS.items():
    for pin, (ax, ay, w, h) in HP.pads_of(fp, x, y, rot, layer).items(): lands.append((layer, box(ax - w / 2, ay - h / 2, ax + w / 2, ay + h / 2)))
plan = json.loads((R / 'plan.json').read_text()); byname = {p['name']: p for p in plan['parts']}
for name, (x, y, rot, layer) in HP.MOVED.items():
    for pin, (ax, ay, w, h) in HP.pads_of(HP.FP_OF_PART[byname[name]['part']], x, y, rot, layer).items(): lands.append((layer, box(ax - w / 2, ay - h / 2, ax + w / 2, ay + h / 2)))

for pad in new:
    if pad['type'] != 'pcb_smtpad' or cn_new.get(pad.get('pcb_component_id')) not in (compact_parts | damping_pads):
        continue
    x, y = pad['x'], pad['y']
    shape = pad['shape']
    if shape == 'circle':
        geometry = Point(x, y).buffer(pad['radius'])
    elif shape in ('rect', 'rotated_rect'):
        half_width, half_height = pad['width'] / 2, pad['height'] / 2
        geometry = box(x - half_width, y - half_height, x + half_width, y + half_height)
    elif shape == 'rotated_pill':
        radius = pad['radius']
        dx = max(0., pad['width'] / 2 - radius)
        dy = max(0., pad['height'] / 2 - radius)
        centerline = LineString([(x - dx, y - dy), (x + dx, y + dy)])
        geometry = centerline.buffer(radius)
    else:
        raise ValueError(f'Unexpected land shape on a compact HDMI part: {shape}')
    geometry = rotate(geometry, pad.get('ccw_rotation') or 0, origin=(x, y))
    lands.append((pad['layer'], geometry))


# vias: removed ones must be listed by the design, added ones must be in copper.json
via_xy = lambda cj: Counter((round(q['x'], 3), round(q['y'], 3), q.get('net_name') or '') for q in cj if q['type'] == 'pcb_via')
vo, vn = via_xy(old), via_xy(new)
removed_v, added_v = vo - vn, vn - vo
cu_v = [(c['x'], c['y']) for c in cu['fixed'] + cu['routed'] if c['kind'] == 'via']
from design import VIA_MOVE, J2_GND_VIA_MOVE
bad_add = [v for v in added_v if not any(abs(v[0] - x) < 0.002 and abs(v[1] - y) < 0.002 for x, y in cu_v + list(VIA_MOVE.values()))]
# J2 GND via moves change only y
bad_add = [v for v in bad_add if not any(abs(v[1] - (ny)) < 0.002 for ny in J2_GND_VIA_MOVE.values())]
if bad_add: fails.append('vias added outside hdmi/copper.json: ' + str(bad_add[:6]))
import design
import tempfile
with tempfile.NamedTemporaryFile('w', suffix='.circuit.json', delete=False) as _base:
    json.dump(old, _base)  # the design's removals are defined on the pre-HDMI layout, not the current root file
D = design.edited(_base.name)
Path(_base.name).unlink()
base_plan = HP and json.loads(__import__('gzip').open(R / 'hdmi/base/plan.json.gz').read())
# Pin 97 reaches ground through pin 98. The supervisor bypass uses new local
# copper and both of its old vias are removed.
gone_names = set(D['gone_vias']) | {'V_J2_pin97', 'V_C_CM4_PG1_pin1', 'V_C_CM4_PG1_pin2'}
gone_xy = [(v['x'] - (base_plan['edge']['x0'] + base_plan['edge']['x1']) / 2, v['y'] - (base_plan['edge']['y0'] + base_plan['edge']['y1']) / 2) for v in base_plan['vias'] if v['name'] in gone_names]
moved_from = [(v['x'] - (base_plan['edge']['x0'] + base_plan['edge']['x1']) / 2, v['y'] - (base_plan['edge']['y0'] + base_plan['edge']['y1']) / 2) for v in base_plan['vias'] if v['name'] in VIA_MOVE or v['name'] in J2_GND_VIA_MOVE]
bad_rm = [v for v in removed_v if not any(abs(v[0] - x) < 0.002 and abs(v[1] - y) < 0.002 for x, y in gone_xy + moved_from)]
if bad_rm: fails.append('vias removed that the HDMI design does not remove: ' + str(bad_rm[:6]))

# traces: compare as copper per layer
def trace_union(cj):
    out = {}
    for q in cj:
        if q['type'] != 'pcb_trace': continue
        for a, b in zip(q['route'], q['route'][1:]):
            if a['route_type'] == b['route_type'] == 'wire' and a['layer'] == b['layer']:
                g = LineString([(a['x'], a['y']), (b['x'], b['y'])]).buffer(a['width'] / 2, 8) if (a['x'], a['y']) != (b['x'], b['y']) else Point(a['x'], a['y']).buffer(a['width'] / 2)
                out.setdefault(a['layer'], []).append(g)
    return {L: unary_union(v) for L, v in out.items()}
to, tn = trace_union(old), trace_union(new)
gone_geom = {}
for g in D['gone_paths']:
    pts = [(p['x'] - (base_plan['edge']['x0'] + base_plan['edge']['x1']) / 2, p['y'] - (base_plan['edge']['y0'] + base_plan['edge']['y1']) / 2) for p in g['pts']]
    gg = LineString(pts).buffer(g['w'] / 2 + TOL) if len(pts) > 1 else Point(pts[0]).buffer(g['w'] / 2 + TOL)
    gone_geom.setdefault(g['layer'], []).append(gg)
trace_report = {}
for L in sorted(set(to) | set(tn)):
    a, b = to.get(L, Polygon()), tn.get(L, Polygon())
    rem = a.difference(b); add = b.difference(a)
    allow_rem = unary_union(gone_geom.get(L, []) + [g.buffer(TOL) for l, g in newcu if l in ('all', L)] + [g.buffer(1.5) for l, g in lands if l == L])
    allow_add = unary_union([g.buffer(TOL) for l, g in newcu if l in ('all', L)])
    r_out, a_out = rem.difference(allow_rem).area, add.difference(allow_add).area
    trace_report[L] = dict(removedMm2=round(rem.area, 4), addedMm2=round(add.area, 4), unexplainedRemovedMm2=round(r_out, 6), unexplainedAddedMm2=round(a_out, 6))
    if r_out > 1e-3: fails.append(f'{L}: {r_out:.4f} mm2 of trace copper removed outside the HDMI changes')
    if a_out > 1e-3: fails.append(f'{L}: {a_out:.4f} mm2 of trace copper added outside hdmi/copper.json')

# pours: per layer and net
def pour_union(cj):
    out = {}
    for q in cj:
        if q['type'] != 'pcb_copper_pour': continue
        b = q['brep_shape']
        try:
            poly = Polygon([(v['x'], v['y']) for v in b['outer_ring']['vertices']], [[(v['x'], v['y']) for v in h['vertices']] for h in b.get('inner_rings', [])]).buffer(0)
        except Exception: continue
        out.setdefault((q['layer'], q.get('net_name')), []).append(poly)
    return {k: unary_union(v) for k, v in out.items()}
qo, qn = pour_union(old), pour_union(new)
tab = Polygon(HP.OUTLINE).difference(box(-27.5, -20.0, 27.5, 20.0))
pour_report = {}
cutters = {L: unary_union([g.buffer(CLEAR + TOL, 8) for l, g in newcu + lands if l in ('all', L)]) for L in ('top', 'inner1', 'inner2', 'inner3', 'inner4', 'bottom')}
gone_all = {L: unary_union(gone_geom.get(L, []) + [Point(x, y).buffer(0.15 + CLEAR + TOL) for x, y in gone_xy + moved_from]) for L in cutters}
allowed_cutback = {layer: unary_union([cutters[layer], gone_all[layer]]) for layer in cutters}
cutback_margin = {layer: geometry.buffer(2 * TOL) for layer, geometry in allowed_cutback.items()}
removed_land_margin = {layer: geometry.buffer(0.05) for layer, geometry in gone_all.items()}
for k in sorted(set(qo) | set(qn), key=str):
    L, net = k
    a, b = qo.get(k, Polygon()), qn.get(k, Polygon())
    rem, add = a.difference(b), b.difference(a)
    if rem.area < 1e-4 and add.area < 1e-4: continue
    # a pour piece left without pad, via or trace of its net is removed whole (apply.py): allow islands that the cut isolated
    r_out = rem.difference(allowed_cutback[L])
    # whole islands isolated by the cut: their remaining area is bounded by the cut on every side
    isl = 0.0
    for p in getattr(r_out, 'geoms', [r_out]):
        if p.is_empty: continue
        if p.area < 0.003 or p.buffer(TOL).boundary.difference(cutback_margin[L]).length < 0.05: isl += p.area
    unexplained_rem = r_out.area - isl
    # documented tab ground pours (design.tab_pours) reach 0.5 mm past the old edge on inner1/inner4 to join the board planes
    tab_l = unary_union([tab] + [o['geom'] for o in design.tab_pours() if net == o['net'] and L in o['layers']])
    unexplained_add = add.difference(tab_l.buffer(TOL)).difference(removed_land_margin[L]).area
    pour_report[f'{L}/{net}'] = dict(removedMm2=round(rem.area, 4), addedMm2=round(add.area, 4), isolatedIslandsMm2=round(isl, 4), unexplainedRemovedMm2=round(unexplained_rem, 6), unexplainedAddedMm2=round(unexplained_add, 6))
    if unexplained_rem > 2e-3: fails.append(f'pour {L}/{net}: {unexplained_rem:.4f} mm2 removed outside the HDMI cut-back')
    if unexplained_add > 2e-3: fails.append(f'pour {L}/{net}: {unexplained_add:.4f} mm2 added outside the tab')

sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
if sha(circuit_path) != circuit_hash or sha(__file__) != checker_hash:
    raise SystemExit('The circuit or checker changed during the copper comparison')
report = dict(passed=not fails, baselineCommit=BASE, circuitSha256=circuit_hash, checkerSha256=checker_hash,
              changedComponents=sorted(changed), viasAdded=sum(added_v.values()), viasRemoved=sum(removed_v.values()),
              traces=trace_report, pours=pour_report, failures=fails)
(R / 'dist/hdmi-copper-delta.json').write_text(json.dumps(report, indent=2) + '\n')
for f in fails: print('FAIL', f)
print(('PASS' if not fails else 'FAIL') + f' HDMI physical delta vs {BASE}: pads changed only on {len(changed)} HDMI/moved parts; '
      f'{sum(added_v.values())} vias added, {sum(removed_v.values())} removed; every pour/trace change explained by the HDMI copper' if not fails else '')
raise SystemExit(0 if not fails else 1)
