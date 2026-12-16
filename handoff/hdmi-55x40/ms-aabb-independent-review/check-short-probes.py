#!/usr/bin/env python3
"""Read-only paired saved20k probe comparison; no solver invocation."""
import json,hashlib,re
from pathlib import Path
import numpy as np
from xml.etree import ElementTree as E
p=Path('/workspace/hdmi-ms-aabb-runtime');H=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();rt=Path('/workspace/hdmi-ms-em-runtime/root/usr');r={};rows={}
for mode in ['original','patched']:
 d=p/('short-'+mode);run=json.loads((d/'run.json').read_text());assert run['success'] and run['marchingRan']and run['exit']==0 and run['guardStop']is None
 for name,h in run['files'].items():assert H(d/name)==h
 for key,f in [('solverSha256',rt/'bin/openEMS'),('originalCSXCADSha256',rt/'lib/x86_64-linux-gnu/libCSXCAD.so.0'),('launcherSha256',p/'run-control.py')]:assert H(f)==run[key]
 assert run['preloadSha256']==(H(p/'libcsxcad_aabb_cull.so')if mode=='patched'else None)
 log=(d/'solver.log').read_text();assert 'Time for 20000 iterations with 104920.00 cells' in log and 'end-criteria of -1000dB' in log
 r[mode]=run
assert (p/'short-original/deck.xml').read_bytes()==(p/'short-patched/deck.xml').read_bytes()
a=E.parse(p/'operator-original/deck.xml').getroot();b=E.parse(p/'short-original/deck.xml').getroot();assert b.find('FDTD').get('NumberOfTimesteps')=='20000';assert a.find('FDTD').get('NumberOfTimesteps')=='80000';b.find('FDTD').set('NumberOfTimesteps','80000');assert E.tostring(a)==E.tostring(b)
for n in ['source_P_ut','source_N_ut','source_P_it','source_N_it','load_P_ut','load_N_ut','load_P_it','load_N_it','et','ht']:
 a=p/'short-original'/n;b=p/'short-patched'/n;x=np.loadtxt(a,comments='%');y=np.loadtxt(b,comments='%');assert np.isfinite(x).all()and x.shape==y.shape and x.tobytes()==y.tobytes();assert x.shape==((20000,2)if n in ['et','ht']else(29,2))
 if n not in ['et','ht']:
  ca=[l for l in a.read_text().splitlines() if l.startswith('%')][1:];cb=[l for l in b.read_text().splitlines()if l.startswith('%')][1:];assert ca==cb
 rows[n]={'shape':list(x.shape),'numericBytesExactlyEqual':True,'numericFloat64Sha256':hashlib.sha256(x.tobytes()).hexdigest(),'maxAbsoluteDifference':0.0,'originalSha256':H(a),'patchedSha256':H(b)}
out={'passed':True,'scope':'Paired20k saved source/load integrated probe and excitation numeric equality only; no spatial field dumps, no new RF calibration/convergence claim.','runs':{m:{k:v for k,v in q.items()if k!='files'}for m,q in r.items()},'allRunFilesRehashed':True,'deckSha256':H(p/'short-original/deck.xml'),'onlyDeclaredNumberOfTimestepsDiffersFromReviewedOperatorDeck':True,'numericOutputs':rows,'actualSupportedAndFallbackUpdates':list(map(int,re.search(r'supported=(\d+) fallback=(\d+)',(p/'short-patched/solver.log').read_text()).groups())),'integratedProbeHeadersExceptCreationTimestampEqual':True,'spatialEorHFieldDumpsCompared':False,'earlyStopFullConvergenceClaim':False}
print(json.dumps(out,indent=2))
