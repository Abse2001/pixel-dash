#!/usr/bin/env python3
import hashlib,json,re,tarfile
from pathlib import Path
from xml.etree import ElementTree as E
p=Path('/workspace/hdmi-ms-aabb-runtime');out=Path('/workspace/hdmi-aabb-independent-review');H=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();rt=Path('/workspace/hdmi-ms-em-runtime/root/usr');runs={};filechecks=[]
for mode in ['original','patched']:
 d=p/('operator-'+mode);run=json.loads((d/'run.json').read_text());assert run['success']and not run['marchingRan']and run['guardStop']is None and run['exit']==1
 for n,h in run['files'].items():assert H(d/n)==h;filechecks.append(str(d/n))
 for n,f in [('solverSha256',rt/'bin/openEMS'),('originalCSXCADSha256',rt/'lib/x86_64-linux-gnu/libCSXCAD.so.0'),('launcherSha256',p/'run-control.py')]:assert H(f)==run[n]
 assert run['preloadSha256']==(H(p/'libcsxcad_aabb_cull.so')if mode=='patched'else None)
 assert 'Running FDTD engine'not in(d/'solver.log').read_text();runs[mode]=run
assert (p/'operator-original/deck.xml').read_bytes()==(p/'operator-patched/deck.xml').read_bytes()
r=E.parse(p/'operator-patched/deck.xml').getroot();props=r.find('.//Properties');polys=r.findall('.//LinPoly');assert len(polys)==12
cohorts=[]
for axis in range(3):
 for negative in [False,True]:
  q=next(q for q in props if q.get('Name')=='control_axis_'+str(axis)+'_'+str(negative));v=q.find('.//LinPoly');assert int(v.get('NormDir'))==axis and(float(v.get('Length'))<0)==negative and len(v.findall('Vertex'))==6;cohorts.append(q.get('Name'))
large=next(q for q in props if q.get('Name')=='control_large_native_concavity');assert len(large.findall('.//Vertex'))==6987
tr=next(q for q in props if q.get('Name')=='control_transformed_fallback');assert tr.find('.//Transformation')is not None
ring=next(q for q in props if q.get('Name')=='control_ring_with_cut');assert len(ring.findall('.//LinPoly'))==4
n=re.search(r'AABB_CULL_UPDATE_RECEIPT supported=(\d+) fallback=(\d+)',(p/'operator-patched/solver.log').read_text());assert tuple(map(int,n.groups()))==(22,2)
subtrees={}
for tag,count in [('LumpedElement',4),('Excitation',2),('ProbeBox',8)]:
 qs=[q for q in props if q.tag==tag];assert len(qs)==count
 subtrees[tag]=[{'name':q.get('Name'),'attributes':q.attrib,'fullSubtreeSha256':hashlib.sha256(E.tostring(q)).hexdigest()}for q in qs]
 if tag=='LumpedElement':assert all(float(q.get('R'))==50 for q in qs)
assert (p/'operator-original/et').read_bytes()==(p/'operator-patched/et').read_bytes();assert (p/'operator-original/ht').read_bytes()==(p/'operator-patched/ht').read_bytes()
g=json.loads((p/'geometry-proof.json').read_text());assert H(p/'aabb-cull.cpp')==g['shimSourceSha256'] and H(p/'libcsxcad_aabb_cull.so')==g['shimSha256']
h=json.loads((p/'headers-receipt.json').read_text());assert H(p/'pinned-source.tar.bz2')==h['sourceTarSha256']
with tarfile.open(p/'pinned-source.tar.bz2')as t:
 for rec in h['files']:assert hashlib.sha256(t.extractfile(rec['member']).read()).hexdigest()==rec['sha256']
extra={}
for n in ['ground-path-proof.json','pec-network-readback.json']:
 a=p/'operator-original'/n;b=p/'operator-patched'/n;aa=json.loads(a.read_text());bb=json.loads(b.read_text());assert aa.pop('operatorSha256')==H(p/'operator-original/operator_dump.vtr');assert bb.pop('operatorSha256')==H(p/'operator-patched/operator_dump.vtr');assert aa==bb;extra[n]={'originalSha256':H(a),'patchedSha256':H(b),'allContentExceptBoundActualVtrHashExactlyEqual':True}
report={'passed':True,'scope':'Finite independent native operator/control/runtime binding review; no EM or PCB qualification.','allRunReceiptFilesRehashed':filechecks,'runtimeSha256':{n:runs['patched'][n]for n in ['solverSha256','originalCSXCADSha256','preloadSha256','launcherSha256']},'shimSourceSha256':H(p/'aabb-cull.cpp'),'pinnedArchiveSha256':h['sourceTarSha256'],'pinnedHeadersRehashed':len(h['files']),'identicalDeckSha256':H(p/'operator-patched/deck.xml'),'resistorProbeExcitationSubtrees':subtrees,'etHtBytesIdentical':True,'representativeControls':{'axisSignedConcaveCohorts':cohorts,'ringDisjointRectanglePolygons':4,'largeNativeConcaveVertexCount':6987,'transformedFallbackPresent':True,'actualSupportedUpdateCalls':22,'actualFallbackUpdateCalls':2},'groundAndPecProofSha256':extra,'operatorReaderComparisonSha256':H(out/'operator-byte-comparison.json'),'actualFloat32MutationNegativeSha256':H(out/'actual-array-negative.json'),'operatorOnlyExit1Explained':'--no-simulation logs demonstrate preprocessing/operator export then no march; not a field solve PASS.'}
(out/'binding-review.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'passed':True,'receipt':str(out/'binding-review.json'),'sha256':H(out/'binding-review.json')},indent=2))
