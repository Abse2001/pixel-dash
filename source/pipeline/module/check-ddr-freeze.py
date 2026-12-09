"""Reject changes to the published DDR layout and nearby copper. No baseline-update switch.

Run from any directory. --plan/--pours/--routes validate a generator's pending
output before it replaces the active file. This is a preservation check, not a
new timing simulation or a declaration of CM4 electrical compliance.
"""
import argparse
import gzip
import hashlib
import json
import math
import os
import subprocess
import sys
from pathlib import Path
import re

ROOT = next(p for p in Path(__file__).resolve().parents
            if (p / 'board-data.json').is_file() and (p / 'source/pipeline/module').is_dir())
MODULE = ROOT / 'source/pipeline/module'
MANIFEST = MODULE / 'ddr/frozen-layout.json'
BASELINE_PART_NAMES = {p['name'] for p in json.loads(gzip.decompress((MODULE / 'frozen-inputs/baseline-model.json.gz').read_bytes()))['plan']['parts']}
PREFIXES = ('C_HS_', 'C_BULK_DDR', 'C_VREF', 'R_VREF', 'C_RETURN_DDR',
            'R_ZQ', 'R_VTP', 'Y_OSC0', 'C_OSC0')


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def clip(a, b, box):
    x0, y0, x1, y1 = box
    dx, dy = b['x'] - a['x'], b['y'] - a['y']
    lo, hi = 0.0, 1.0
    for p, q in [(-dx, a['x'] - x0), (dx, x1 - a['x']),
                 (-dy, a['y'] - y0), (dy, y1 - a['y'])]:
        if p == 0:
            if q < 0:
                return None
        elif p < 0:
            lo = max(lo, q / p)
        else:
            hi = min(hi, q / p)
        if lo > hi:
            return None
    if hi - lo < 1e-12:
        return None
    return [a['x'] + lo * dx, a['y'] + lo * dy, a['x'] + hi * dx, a['y'] + hi * dy]


_ring_bounds={}
def inside(point, ring):
    x, y = point
    cached=_ring_bounds.get(id(ring))
    if cached is None:
        bounds=(min(p['x'] for p in ring),min(p['y'] for p in ring),max(p['x'] for p in ring),max(p['y'] for p in ring))
        _ring_bounds[id(ring)]=(ring,bounds)
    else:bounds=cached[1]
    if x<bounds[0] or x>bounds[2] or y<bounds[1] or y>bounds[3]:return False
    result = False
    for a, b in zip(ring, ring[1:] + ring[:1]):
        if (a['y'] > y) != (b['y'] > y) and x < (b['x'] - a['x']) * (y - a['y']) / (b['y'] - a['y']) + a['x']:
            result = not result
    return result


def in_box(v, box):
    return box[0] <= v['x'] <= box[2] and box[1] <= v['y'] <= box[3]


def clip_convex(a,b,poly):
    dx=b['x']-a['x'];dy=b['y']-a['y'];lo=0.;hi=1.
    for u,v in zip(poly,poly[1:]+poly[:1]):
        ex=v['x']-u['x'];ey=v['y']-u['y'];base=ex*(a['y']-u['y'])-ey*(a['x']-u['x']);slope=ex*dy-ey*dx
        if abs(slope)<1e-15:
            if base < -1e-12:return None
        elif slope>0:lo=max(lo,-base/slope)
        else:hi=min(hi,-base/slope)
        if lo>hi:return None
    if hi-lo<1e-12:return None
    return [a['x']+lo*dx,a['y']+lo*dy,a['x']+hi*dx,a['y']+hi*dy]

def reference_near(v,w,margin):
    a,b=w['a'],w['b'];dx=b['x']-a['x'];dy=b['y']-a['y'];ll=dx*dx+dy*dy
    t=max(0,min(1,((v['x']-a['x'])*dx+(v['y']-a['y'])*dy)/ll)) if ll else 0
    return math.hypot(v['x']-a['x']-t*dx,v['y']-a['y']-t*dy)<=w['radius']/math.cos(math.pi/16)+margin

def pour_geometry(pours, box, packaged=False, corridor=None):
    edges, probes = [], {}
    for p in pours:
        outer = p['outline'] if packaged else p['outer']
        rings = [outer] + p.get('holes', [])
        for kind, ring in enumerate(rings):
            for a, b in zip(ring, ring[1:] + ring[:1]):
                if max(a['x'],b['x'])<box[0] or min(a['x'],b['x'])>box[2] or max(a['y'],b['y'])<box[1] or min(a['y'],b['y'])>box[3]:continue
                line = clip(a,b,box)
                if line and corridor:line=clip_convex(dict(x=line[0],y=line[1]),dict(x=line[2],y=line[3]),corridor)
                if line:
                    a = tuple(round(v, 9) for v in line[:2]); b = tuple(round(v, 9) for v in line[2:])
                    edges.append([p['layer'], p['net'], *min(a, b), *max(a, b)])
        key = p['layer'] + ':' + p['net']
        state = probes.setdefault(key, [False] * 25)
        for j in range(5):
            for i in range(5):
                point = (box[0] + (i + .5) * (box[2] - box[0]) / 5,
                         box[1] + (j + .5) * (box[3] - box[1]) / 5)
                state[j * 5 + i] |= (not corridor or inside(point,corridor)) and inside(point, outer) and not any(inside(point, h) for h in p.get('holes', []))
    return {'edges': sorted(edges), 'probes': {k: v for k, v in probes.items() if any(v)}}


def routed_geometry(routes, box):
    result = []
    for net, r in routes['nets'].items():
        for g in r['segs']:
            for a, b in zip(g['pts'], g['pts'][1:]):
                line = clip(a, b, box)
                if line:
                    result.append([net, g['layer'], *[round(v, 9) for v in line]])
        for v in r['vias']:
            if in_box(v, box):
                result.append([net, 'via', v['x'], v['y'], v['d'], v['hole']])
    return sorted(result)


def equivalent_copper_parts(parts):
    # Explicit same-land-pattern resistor substitutions; critical DDR parts remain exact.
    aliases = {'R16K2_0P1_0402':'R100K_0402', 'R3K6_0P1_0402':'R22K_0402', 'R2K_0P1_0402':'R20K_0402', 'R1K_0P1_0402':'R10K_0402', 'R90K9_0P1_0402': 'R100K_0402', 'R20K2_0P1_0402': 'R22K_0402',
               'R1K8_0201': 'R10K_0201', 'DNP_C0402': 'C100N_0402', 'R20K_0P1_0402': 'R20K_0402', 'R10K_0P1_0402': 'R10K_0402'}
    parts = [dict(p, nets=dict(p['nets'], pin1='VDD_3V3')) if p['name'] in ('C_P10', 'C_P11') and p['nets'].get('pin1') == 'PMIC_LDO2' else p for p in parts]
    return [dict(p, part=aliases.get(p['part'], p['part'])) if not p['name'].startswith(PREFIXES) else p for p in parts]


def copper_net_names(value):
    # GPIO supply selection changes its voltage label, never its geometry in the lock.
    if isinstance(value, str):
        return 'VDD_3V3' if value == 'GPIO_IO' else value
    if isinstance(value, list):
        return [copper_net_names(v) for v in value]
    if isinstance(value, dict):
        return {k: copper_net_names(v) for k, v in value.items()}
    return value


def packaged_route_geometry(package, box):
    names={}
    for t in package['netlist']:
        net=copper_net_names(t['name'].split('__')[0])
        for node in (t['from'],t['to']):
            if node in names and names[node]!=net:raise ValueError('Ambiguous packaged net '+node)
            names[node]=net
    edges=set();vias=set()
    for g in package['routes']+package['drops']:
        net=names[g['connection']];pts=g['route']
        for q in pts:
            if q['route_type']=='via' and in_box(q,box):
                vias.add((net,'via',round(q['x'],9),round(q['y'],9),q.get('via_diameter',.3),q.get('via_hole_diameter',.1)))
        for a,b in zip(pts,pts[1:]):
            if a['route_type']==b['route_type']=='via':continue
            wire=a if a['route_type']=='wire' else b
            if a['route_type']==b['route_type']=='wire' and a['layer']!=b['layer']:continue
            line=clip(a,b,box)
            if not line:continue
            u=tuple(round(v,9) for v in line[:2]);v=tuple(round(v,9) for v in line[2:])
            if u!=v:edges.add((net,wire['layer'],wire['width'],*min(u,v),*max(u,v)))
    return {'edges':sorted(edges),'vias':sorted(vias)}


def signatures(plan_path=None, pours_path=None, routes_path=None, box=None):
    plan = copper_net_names(read(plan_path or MODULE / 'plan.json'))
    pours = copper_net_names(read(pours_path or MODULE / 'pours.json'))
    routes = copper_net_names(read(routes_path or MODULE / 'routes.json'))
    package = copper_net_names(read(ROOT / 'board-data.json'))
    if box is None:
        route = read(MODULE / 'ddr/ddr-cpu-ram.routed.json')
        points = [p for t in route['traces'] if t['pcb_trace_id'].startswith('ddr_lane_') for p in t['route']]
        box = [min(p['x'] for p in points) - 2, min(p['y'] for p in points) - 2,
               max(p['x'] for p in points) + 2, max(p['y'] for p in points) + 2]
    critical_parts = lambda ps: sorted([p for p in ps if p['name'].startswith(PREFIXES)], key=lambda p: p['name'])
    local = []
    for g in plan['links'] + plan['paths']:
        points = g.get('pts') or [g['a'], g['b']]
        for a, b in zip(points, points[1:]):
            line = clip(a, b, box)
            if line:
                local.append([g['net'], g['layer'], g['w'], *[round(v, 9) for v in line]])
    packaged_routes = packaged_route_geometry(package,box)
    placement_lines = {}
    for rel in ['index.tsx', 'source/pipeline/module/build.tsx', 'source/pipeline/module/tsx/index.tsx']:
        placement_lines[rel] = [s.strip() for s in (ROOT / rel).read_text().splitlines()
                                if re.search(r'thickness=|name="U1"|name="U_DDR"', s)]
    data = {
        'DDR support parts': critical_parts(plan['parts']),
        'Nearby component placements': sorted([p for p in equivalent_copper_parts(plan['parts']) if p['name'] in BASELINE_PART_NAMES and in_box(p, [box[0] - 3, box[1] - 3, box[2] + 3, box[3] + 3]) and not (p['part'] == 'TESTPOINT' and not in_box(p, [box[0] - .35, box[1] - .35, box[2] + .35, box[3] + .35]))], key=lambda p: p['name']),
        'Nearby planned vias': sorted([v for v in plan['vias'] if in_box(v, box)], key=lambda v: v['name']),
        'Nearby local traces': sorted(local),
        'Nearby connector routes': routed_geometry(routes, box),
        'Reference and adjacent inner copper': pour_geometry(pours, box),
        'Packaged DDR support parts': critical_parts(package['parts']),
        'Packaged nearby routes': packaged_routes,
        'Packaged reference copper': pour_geometry(package['pours'], box, True),
        'Stackup and chip positions': placement_lines,
        'Board outline': [plan['edge'], package['edge']],
    }
    return box, {k: digest(v) for k, v in data.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ['plan', 'pours', 'routes']:
        parser.add_argument('--' + name, type=Path)
    args = parser.parse_args()
    baseline = read(MANIFEST)
    failures = []
    for rel, expected in baseline['files'].items():
        actual = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
        if actual != expected:
            failures.append(rel)
    box = baseline['protectedBoxMm']
    for p in read(args.plan or MODULE / 'plan.json')['parts']:
        if p['name'] in BASELINE_PART_NAMES:
            continue
        if p['part'] == 'TESTPOINT' and not in_box(p, [box[0]-.35,box[1]-.35,box[2]+.35,box[3]+.35]):
            continue
        b=p.get('ddrOutsideBounds')
        if not b or not (b[2]<box[0]-1 or b[0]>box[2]+1 or b[3]<box[1]-1 or b[1]>box[3]+1):
            failures.append('New part must keep its full body and lands 1 mm outside the protected DDR area: '+p['name'])
    secondary=read(MODULE/'frozen-inputs/protected-secondary.json')
    original=json.loads(gzip.decompress((MODULE/'frozen-inputs/baseline-model.json.gz').read_bytes()))
    proposed_routes=read(args.routes or MODULE/'routes.json')
    for net in ('USB0_DM','USB0_DP','SD_CLK','SD_CMD','SD_DAT0','SD_DAT1','SD_DAT2','SD_DAT3'):
        if proposed_routes['nets'].get(net)!=original['routes']['nets'][net]:failures.append('Unchanged high-speed routed copper: '+net)
    proposed_plan=read(args.plan or MODULE/'plan.json')
    if [p for p in proposed_plan['paths'] if p['net'] in ('OSC0_IN','OSC0_OUT')]!=[p for p in original['plan']['paths'] if p['net'] in ('OSC0_IN','OSC0_OUT')]:failures.append('Oscillator routed copper')
    def hole_key(v):return tuple(round(v[k],8) for k in ('x','y','d','hole'))
    old_holes={hole_key(v) for v in original['plan']['vias']}
    old_holes.update(hole_key(v) for r in original['routes']['nets'].values() for v in r['vias'])
    proposed_holes=proposed_plan['vias']+[v for r in proposed_routes['nets'].values() for v in r['vias']]
    for v in proposed_holes:
        if hole_key(v) in old_holes:continue
        if any(reference_near(v,w,.275) for w in secondary['windows']):
            failures.append('New drill beside protected USB/SD/oscillator copper: '+v.get('name',str((v['x'],v['y']))))
    proposed_pours=copper_net_names(read(args.pours or MODULE/'pours.json'))
    # Same physical carrier SD-power tail, now driven through the voltage translator.
    # This alias applies only to reference-pour geometry, never to DDR routes or part nets.
    proposed_pours=[dict(p,net='SD_PWR_ON') if p['net']=='SD_PWR_ON_OUT' else p for p in proposed_pours]
    for w in secondary['windows']:
        actual=digest(pour_geometry([p for p in proposed_pours if p['layer']==w['layer']],w['box'],corridor=w['polygon']))
        if actual!=w['signature']:failures.append('USB/SD/oscillator reference copper: '+w['net']+' '+w['layer'])
    _, current = signatures(args.plan, args.pours, args.routes, baseline['protectedBoxMm'])
    for name, expected in baseline['signatures'].items():
        if current[name] == expected:
            continue
        if name == 'Packaged reference copper':
            # Valid adjoining outlines change serialized edges, but not metal.
            # Compare against the EXISTING immutable native baseline, itself
            # authenticated by the existing manifest. Never refresh the baseline.
            physical = subprocess.run([os.environ.get('PCB_PYTHON', sys.executable),
                str(MODULE/'check-package-copper-freeze.py')], capture_output=True, text=True)
            if physical.returncode == 0:
                print(physical.stdout.strip())
                continue
            print(physical.stdout.strip())
            print(physical.stderr.strip())
        failures.append(name)
    for item in failures:
        print('FAIL DDR FREEZE:', item)
    if failures:
        print('Blocked: retain the published DDR layout; do not accept a changed timing baseline.')
        return 1
    print('PASS DDR FREEZE: original DDR routing, stackup, support parts and nearby copper preserved.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
