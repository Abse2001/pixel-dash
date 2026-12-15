#!/usr/bin/env python3
"""Measure actual-native pour differences against frozen ROIs without changing references."""
import argparse
import gzip
import hashlib
import json
import sys
from pathlib import Path
from shapely.geometry import Polygon, box
from shapely.affinity import translate

p = argparse.ArgumentParser()
p.add_argument('recovered_native')
p.add_argument('candidate_native_gzip')
p.add_argument('repository')
p.add_argument('output')
a = p.parse_args()
repo = Path(a.repository)
sys.path.insert(0, str(repo / 'source/pipeline/checks'))
from ddr_cam import filled_region

def read(path):
    raw = Path(path).read_bytes()
    if str(path).endswith('.gz'):
        raw = gzip.decompress(raw)
    return raw, json.loads(raw)

raw0, rows0 = read(a.recovered_native)
raw1, rows1 = read(a.candidate_native_gzip)
assert hashlib.sha256(raw0).hexdigest() == '957df71c175f9c67d2dd97b512df4e80b8bfc953c6a9f40359ce383131d4fbd8'
mod = repo / 'source/pipeline/module'
pins = {'ddr/frozen-layout.json': '4e6483b82ac82cc4fe8e79bbf7c23d141e0e8b2be22051818dc8ae8d647a531a',
        'frozen-inputs/protected-secondary.json': 'c163bd03549d01f3cade256ff759aabb896a4378f2be4d9bf9aee64dd9a50ced',
        'frozen-inputs/baseline-model.json.gz': '32918d9e2886ea40660901934c0de7ebab07a7ad99af5afab3e9391a5af7c294'}
for name, sha in pins.items():
    assert hashlib.sha256((mod / name).read_bytes()).hexdigest() == sha
assert hashlib.sha256((repo / 'source/pipeline/checks/ddr_cam.py').read_bytes()).hexdigest() == 'c8f7fc940d64e0132347d92f69d9577dc183f5bb668a3e6249bf11efd2929c38'
lock = json.loads((mod / 'ddr/frozen-layout.json').read_bytes())
secondary = json.loads((mod / 'frozen-inputs/protected-secondary.json').read_bytes())
# Current native frame is centered at(0,0). Legacy board edge is
# [-77.7,-22.7] x [-3,37], centre(-50.2,17). Compare in native coordinates.
windows = [('DDR', None, translate(box(*lock['protectedBoxMm']), 50.2, -17))]
windows += [(w['net'], w['layer'], translate(Polygon([(v['x'],v['y']) for v in w['polygon']]),50.2,-17)) for w in secondary['windows']]

def inventory(rows):
    board = next(q for q in rows if q['type'] == 'pcb_board')
    assert board['width'] == 55 and board['height'] == 40
    return {q['pcb_copper_pour_id']:q for q in rows if q['type'] == 'pcb_copper_pour'}

def shape(q):
    if q is None:
        return Polygon()
    b = q['brep_shape']
    poly = Polygon([(v['x'],v['y']) for v in b['outer_ring']['vertices']],
                   [[(v['x'],v['y']) for v in h['vertices']] for h in b.get('inner_rings',[])])
    return poly if poly.is_valid else filled_region(poly)

before, after = inventory(rows0), inventory(rows1)
changes = []
for ident in sorted(before.keys() | after.keys()):
    q, r = before.get(ident), after.get(ident)
    if q == r:
        continue
    if q and r:
        assert (q['layer'],q['net_name']) == (r['layer'],r['net_name']), 'Net/layer identity change requires separate review'
    owner = q or r
    left, right = shape(q), shape(r)
    diff = left.symmetric_difference(right)
    hits = []
    for name, layer, roi in windows:
        if layer and owner['layer'] != layer:
            continue
        area = diff.intersection(roi).area
        if area > 1e-10:
            hits.append({'window':name,'layer':layer,'changedAreaMm2':area})
    changes.append({'id':ident,'kind':'added' if q is None else 'removed' if r is None else 'modified',
                    'layer':owner['layer'],'net':owner['net_name'],
                    'wholeChangedAreaMm2':diff.area,
                    'boundsNativeMm':list(diff.bounds) if not diff.is_empty else [],
                    'protectedHits':hits})
out = {'scope':__doc__,'producerSha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
       'recoveredNativeSha256':hashlib.sha256(raw0).hexdigest(),
       'candidateNativeSha256':hashlib.sha256(raw1).hexdigest(),
       'referencePins':pins,'protectedWindows':len(windows),
       'changedPourCount':len(changes),'changes':changes,
       'incrementalProtectedCopperUnchanged':not any(q['protectedHits'] for q in changes),
       'limits':['Actual copper-pour lineage only, not a full release or electrical gate',
                 'No baseline/reference edits or assertion that the historical baseline matches recovered native',
                 'No claim about traces, drills, components, SI or mounted tests'],
       'manufacturingHold':True}
Path(a.output).write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({'changedPours':len(changes),'protectedIntrusions':[q['id'] for q in changes if q['protectedHits']]}))
