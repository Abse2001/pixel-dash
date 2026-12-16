#!/usr/bin/env python3
from pathlib import Path
import tarfile,hashlib,json,math
p=Path('/workspace/hdmi-ms-aabb-runtime/pinned-source.tar.bz2');w=Path('/workspace/hdmi-ms-waveform-review');h=Path(__file__).resolve().parent;expected='72dced308943e121c4a9e111656f28871049d98260ceddc6ffd1bebecd8ec885';assert hashlib.sha256(p.read_bytes()).hexdigest()==expected
rows=[]
with tarfile.open(p,'r:bz2')as t:
 for tail in ['openEMS/FDTD/excitation.cpp','openEMS/FDTD/excitation.h','openEMS/tools/useful.cpp']:
  mm=[m for m in t.getmembers()if m.name.endswith('/'+tail)];assert len(mm)==1;data=t.extractfile(mm[0]).read()
  if 'FDTD'in tail:assert data==(w/Path(tail).name).read_bytes()
  else:assert b'return floor(T0/2/dT);'in data
  rows.append(dict(member=mm[0].name,sha256=hashlib.sha256(data).hexdigest(),bytes=len(data),sourceRole='Exact local Excitation class'if'FDTD'in tail else'Native Nyquist formula'))
for name in ['old','baseband']:
 m=json.loads((w/(name+'.json')).read_text());assert math.floor((1/m['fmaxHz'])/2/m['dtSeconds'])==m['nyquistSteps']==3956
(h/'source-archive-peer.json').write_text(json.dumps(dict(sourceTarSha256=expected,members=rows,independentNativeNyquistFormula3956=True,noExtractionOrCompilation=True),indent=2)+'\n');print('PASS pinned source members and native Nyquist formula')
