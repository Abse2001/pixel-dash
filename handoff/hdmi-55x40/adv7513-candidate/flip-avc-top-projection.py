#!/usr/bin/env python3
"""Retained83-ball identity; explicit unmirror-before-rotation TOP trial, no copper/drill deletion."""
import copy,gzip,hashlib,importlib.util,json,math
from pathlib import Path
h=lambda b:hashlib.sha256(b).hexdigest();here=Path(__file__).resolve().parent;src=Path('/workspace/hdmi-adv-rext-nearest-route-v45');out=Path('/workspace/hdmi-adv-avc-top-projection-v46');raw=gzip.decompress((src/'native-floorplan.circuit.json.gz').read_bytes());assert h(raw)=='9f4cbaf9c92c8c3ee85f7e16fa26d9869d01c21a3f542b0f31513f80625af1a7';r=json.loads(raw);old=copy.deepcopy(r);c=next(q for q in r if q['type']=='pcb_component' and q['source_component_id']=='source_component_adv_U_VIDEO_ISO');cid=c['pcb_component_id'];assert c['layer']=='bottom' and c['rotation']==0;ox,oy=c['center']['x'],c['center']['y'];cx,cy=-16.,-15.5
# Mnew * R90 * Mold: unmirrorBOTTOM X first, then TOP90.
def point(x,y):dx,dy=x-ox,y-oy;return cx-dy,cy-dx
def change(v,key=None):
 if key=='rotation':return copy.deepcopy(v)
 if isinstance(v,list):
  z=[change(x) for x in v]
  return list(reversed(z)) if key=='points' else z
 if not isinstance(v,dict):return copy.deepcopy(v)
 z={k:change(x,k) for k,x in v.items()}
 if 'x' in v and 'y' in v:z['x'],z['y']=point(v['x'],v['y'])
 return z
changed=[]
for i,q in enumerate(r):
 if q.get('pcb_component_id')!=cid:continue
 z=change(q)
 if 'layer' in q:z['layer']='top'
 if 'layers' in q:z['layers']=['top']
 if q['type']=='pcb_component':z.update(rotation=90,width=q['height'],height=q['width'],pin1_location='leftside_bottom',display_offset_x=str(cx-50.2)+'mm',display_offset_y=str(cy+17)+'mm')
 if q['type']=='cad_component':z['rotation']=dict(x=0,y=0,z=90);z['position']['z']=abs(q['position']['z'])
 if q['type'] in ['pcb_smtpad','pcb_solder_paste'] and q.get('shape') not in ['circle','polygon'] and 'width' in q:z['width'],z['height']=q['height'],q['width']
 r[i]=z;changed.append(dict(type=q['type'],id=q.get(q['type']+'_id')))
oldids={q['pcb_smtpad_id']:q for q in old if q['type']=='pcb_smtpad' and q['pcb_component_id']==cid};pads=[q for q in r if q['type']=='pcb_smtpad' and q['pcb_component_id']==cid];assert len(pads)==83
sp={q['source_port_id']:q for q in r if q['type']=='source_port'};pp={q['pcb_port_id']:q for q in r if q['type']=='pcb_port'};witness=[];rows=['A','B','C','D','E','F','G','H','J','K','L','M','N','P']
for p in pads:
 po=sp[pp[p['pcb_port_id']]['source_port_id']];name=po['name'];ri=rows.index(name[:-1]);col=int(name[-1]);canonical=((col-1-2.5)*.65,(6.5-ri)*.65);expected=(cx-canonical[1],cy+canonical[0]);assert abs(p['x']-expected[0])<1e-9 and abs(p['y']-expected[1])<1e-9 and p['radius']==.125;assert (pp[p['pcb_port_id']]['x'],pp[p['pcb_port_id']]['y'])==(p['x'],p['y']);witness.append(dict(pin=name,x=p['x'],y=p['y'],sourcePortSha256=h(json.dumps(po,sort_keys=True,separators=(',',':')).encode())))
assert [q for q in old if q.get('pcb_component_id')!=cid]==[q for q in r if q.get('pcb_component_id')!=cid];assert [q for q in old if q['type'].startswith('source_')]==[q for q in r if q['type'].startswith('source_')];assert [q for q in old if q['type'] in ['pcb_trace','pcb_via','pcb_copper_pour']]==[q for q in r if q['type'] in ['pcb_trace','pcb_via','pcb_copper_pour']]
# The retained PCB terminal hints are physical associations, not moved conductor geometry.
assert not any(q['type']=='pcb_trace' and any(v.get(k) in {p['pcb_port_id'] for p in pads} for v in q['route'] for k in ['start_pcb_port_id','end_pcb_port_id']) for q in r)
spec=importlib.util.spec_from_file_location('ddr',here.parents[2]/'source/pipeline/module/ddr/check-reference-revision.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.check(r);out.mkdir(exist_ok=False);b=json.dumps(r,separators=(',',':')).encode();(out/'native-floorplan.circuit.json.gz').write_bytes(gzip.compress(b,mtime=0));placed=[q for q in json.load(open(src/'placed-pads.json')) if q['ref']!='U_VIDEO_ISO'];labels={q['subcircuit_connectivity_map_key']:q['name'] for q in r if q['type']=='source_net' and q.get('subcircuit_connectivity_map_key')}
for p in pads:
 po=sp[pp[p['pcb_port_id']]['source_port_id']];placed.append(dict(pcbSmtpadId=p['pcb_smtpad_id'],ref='U_VIDEO_ISO',pin=po['name'],net=labels.get(po['subcircuit_connectivity_map_key'],'NC:U_VIDEO_ISO.'+po['name']),layer='top',x=p['x'],y=p['y'],width=.25,height=.25,shape='circle'))
(out/'placed-pads.json').write_text(json.dumps(placed,indent=2)+'\n');spec=importlib.util.spec_from_file_location('delta',here.parent/'compact-circuit-delta.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);original=Path('/workspace/hdmi-exact/restored/layout-zero-clearance.circuit.json').read_bytes();patch=m.create(original,b);assert m.restore(original,patch)==b;(out/'candidate.delta.json.gz').write_bytes(gzip.compress(m.encode(patch),mtime=0));receipt=dict(inputSha256=h(raw),candidateSha256=h(b),producerSha256=h(Path(__file__).read_bytes()),transform='TOP=R90*(unmirrorX oldBOTTOM),center(-16,-15.5)',centerMm=[cx,cy],side='top',rotation=90,all83PinIdentitiesProved=witness,changedOwnedRows=changed,allSourceRowsUnchanged=True,allExistingTraceViaPourRecordsUnchanged=True,approvedDdrLedgerPassed=True,knownFiveForeignDrillConflictsRetained=['m_via_813','m_via_817','m_via_826','m_via_870','m_via_935'],topPasteMaskProjectionIndependentReviewPending=True,scope='Incomplete projection only; old trace/pour contacts not yet repaired',fullNativeElectricalPassed=False,manufacturingHold=True);(out/'avc-top-projection-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(h(b))
