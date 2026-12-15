#!/usr/bin/env python3
"""Select mutually spaced sites from the finite, read-only four-via search."""
import argparse
import hashlib
import itertools
import json
import math
from pathlib import Path

p = argparse.ArgumentParser()
p.add_argument('search_result')
p.add_argument('output')
a = p.parse_args()
raw = Path(a.search_result).read_bytes()
d = json.loads(raw)
assert d['baseV45Sha256'] == '9f4cbaf9c92c8c3ee85f7e16fa26d9869d01c21a3f542b0f31513f80625af1a7'
assert d['projectionV46Sha256'] == '2313b69d38fb1d6b4c27abb1f7e63547a96b0afcb4192247eb0d480312783788'
assert d['scriptSha256'] == hashlib.sha256(Path(__file__).with_name('search-four-fine-center.py').read_bytes()).hexdigest()
assert d['virtualAvc']['centerMm'] == [-15.95, -15.45]
r = d['results']
options = {k: v['nearestRequiringOnlyPourRework'] for k, v in r.items()}
# Only 813/870 have overlapping search windows. 817/935 windows are disjoint
# from these and each other; the final complete pair matrix still checks all.
pairs = []
for x, y in itertools.product(options['m_via_813'], options['m_via_870']):
    gap = math.dist(x['centerMm'], y['centerMm']) - .25
    if gap >= .15 - 1e-9:
        pairs.append((x['foreignPourObjects'] + y['foreignPourObjects'],
                      x['distanceMm'] + y['distanceMm'], x, y))
assert pairs
pairs.sort(key=lambda v: v[:2])
chosen = {'m_via_813': pairs[0][2], 'm_via_870': pairs[0][3],
          'm_via_817': options['m_via_817'][0],
          'm_via_935': options['m_via_935'][0]}
gaps = [{'a': x, 'b': y,
         'landGapMm': math.dist(u['centerMm'], v['centerMm']) - .25,
         'holeWallGapMm': math.dist(u['centerMm'], v['centerMm']) - .15}
        for (x, u), (y, v) in itertools.combinations(chosen.items(), 2)]
assert all(q['landGapMm'] >= .15 - 1e-9 and q['holeWallGapMm'] >= .2 - 1e-9 for q in gaps)
assert all(q['allFixedMetalAndDdrAndHoleWallsClear'] and q['requiresNewAntipads'] for q in chosen.values())
out = {'scope': __doc__, 'searchResultSha256': hashlib.sha256(raw).hexdigest(),
       'scriptSha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
       'inputScriptSha256': d['scriptSha256'], 'virtualAvc': d['virtualAvc'],
       'sites': chosen, 'allPairGapsMm': gaps,
       'retainedVia826Unchanged': True,
       'limits': ['Opportunity only; no native edit, reconnection or return-path proof',
                  'Per-via search retains other original holes; this additionally checks all selected new pairs',
                  'No assertion that a shortest centreline is a legal route',
                  'All prospective copper removal must pass unchanged protected-region guards',
                  'Body, source, CAM, mounted and HDMI qualification remain open'],
       'manufacturingHold': True}
Path(a.output).write_text(json.dumps(out, indent=2) + '\n')
print(json.dumps({k: v['centerMm'] for k, v in chosen.items()}))
