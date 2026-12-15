#!/usr/bin/env python3
"""Held common-native TOP ground continuity increment; no new drills or pour edits."""
import copy,gzip,importlib.util,json,os
from pathlib import Path
from via_diagnostic_geometry import SHA,model,protection,assert_exterior
here=Path(__file__).parent;src=Path('/workspace/hdmi-adv-four-via-reconnected-v59');out=Path('/workspace/hdmi-adv-avc-top-ground-v61');assert not out.exists();assert os.statvfs('/workspace').f_bavail*os.statvfs('/workspace').f_frsize>2147483648;raw=gzip.decompress((src/'native-floorplan.circuit.json.gz').read_bytes());assert SHA(raw)=='a2c3f654018bd4b3829adb18f22870cec0380e6b935eb3959badf84b0e1159d4';r=json.loads(raw);old=copy.deepcopy(r);regs=protection(r,'/workspace/hdmi-adv-bulk1v8-bottom-v50/connectivity-r4/plan.json');objects,holes=model(r);ps={o['id'].split('_')[-1]:o for o in objects if o['kind']=='pad' and o['id'].startswith('pcb_smtpad_adv_U_VIDEO_ISO_') and o['net']=='GND'};assert len(ps)==17;mid=-15.45;paths=[('bus',[(-18.875,mid),(-13.025,mid)]),('return935',[(-18.875,-15.125),(-18.875,-14.8),(-19.85,-14.8),(-19.85,-16.05)])]
for label in ['C','E','F','G','J','K','M']:
 pts=[(o['core'].centroid.x,o['core'].centroid.y) for k,o in ps.items() if k.startswith(label)];x=pts[0][0];ys=[p[1] for p in pts]+[mid];paths.append((label,[(x,min(ys)),(x,max(ys))]))
for label in ['N5','N6']:
 a=ps[label]['core'].centroid;b=ps['M'+label[1:]]['core'].centroid;paths.append((label,[(a.x,a.y),(b.x,b.y)]))
receipts=[]
for label,pts in paths:
 tid='pcb_trace_adv_avc_ground_'+label;t=dict(type='pcb_trace',pcb_trace_id=tid,net_name='GND',subcircuit_id='subcircuit_source_group_1',route=[dict(route_type='wire',layer='top',x=x,y=y,width=.1) for x,y in pts]);r.append(t)
obs,holes=model(r);via={q['pcb_via_id']:q for q in r if q['type']=='pcb_via'};find=[]
for label,pts in paths:
 tid='pcb_trace_adv_avc_ground_'+label;ss=[o for o in obs if o['id']==tid];rr=[]
 for s in ss:
  assert_exterior(s['geometry'],regs)
  for o in obs:
   if o['layer']=='top' and o['net']!='GND':
    gap=s['core'].distance(o['core'])-s['radius']-o['radius']
    if gap<.1-1e-8:find.append(dict(route=tid,segment=s['segment'],other=o['id'],kind='foreign-copper',gapMm=gap))
  for h in holes:
   if label=='return935' and h['id']=='m_via_935':continue
   gap=s['core'].distance(h['center'])-s['radius']-h['radius']
   if gap<.2-1e-8:find.append(dict(route=tid,segment=s['segment'],other=h['id'],kind='nonterminal-hole',gapMm=gap))
 receipts.append(dict(id=tid,pointsMm=pts,lengthMm=sum(s['core'].length for s in ss),all438RegionSupportsExterior=True))
# Preserve rejected trial bytes too; never conceal clearance failures.
out.mkdir();b=json.dumps(r,separators=(',',':')).encode();(out/'native-floorplan.circuit.json.gz').write_bytes(gzip.compress(b,mtime=0));(out/'placed-pads.json').write_bytes((src/'placed-pads.json').read_bytes());sp=importlib.util.spec_from_file_location('delta',here.parent/'compact-circuit-delta.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);orig=Path('/workspace/hdmi-exact/restored/layout-zero-clearance.circuit.json').read_bytes();d=m.create(orig,b);assert m.restore(orig,d)==b;(out/'candidate.delta.json.gz').write_bytes(gzip.compress(m.encode(d),mtime=0));report=dict(inputSha256=SHA(raw),candidateSha256=SHA(b),producerSha256=SHA(Path(__file__).read_bytes()),routes=receipts,newGroundPadCount=17,retainedMainGroundVia935=True,sourceAndExistingAllPhysicalRecordsUnchanged=True,noNewDrillsOrPours=True,clearanceFindings=find,clearancePassed=not find,groundContinuityNotYetReplayed=True,groundImpedanceOrFullBoardQualification=False,manufacturingHold=True);(out/'ground-bus-receipt.json').write_text(json.dumps(report,indent=2)+'\n');print(SHA(b),'findings',len(find));print(json.dumps(find[:15],indent=2))
