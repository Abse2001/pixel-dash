#!/usr/bin/env python3
"""Independent TCA9517 translation/mirroring and scoped mechanical envelope audit."""
import argparse,gzip,hashlib,json,math,importlib.util
from pathlib import Path
from shapely.geometry import Point,box
p=argparse.ArgumentParser();p.add_argument('before',type=Path);p.add_argument('directory',type=Path);a=p.parse_args();load=lambda p:json.loads(gzip.decompress(p.read_bytes()));old=load(a.before);r=load(a.directory/'native-floorplan.circuit.json.gz');cid='pcb_component_174';c=next(q for q in r if q['type']=='pcb_component' and q['pcb_component_id']==cid);center=c['center'];layer=c['layer'];beforepads={q['pcb_smtpad_id']:q for q in old if q['type']=='pcb_smtpad' and q['pcb_component_id']==cid};pads=[q for q in r if q['type']=='pcb_smtpad' and q['pcb_component_id']==cid];assert len(pads)==8
for q in pads:
 o=beforepads[q['pcb_smtpad_id']];wantx=center['x']+(o['x']-23.6)*(-1 if layer=='bottom' else 1);wanty=center['y']+o['y']+11;assert math.isclose(q['x'],wantx,abs_tol=1e-10) and math.isclose(q['y'],wanty,abs_tol=1e-10);assert q['pcb_port_id']==o['pcb_port_id'] and q['width']==o['width'] and q['height']==o['height']
# Keep body and maximum leads/land envelope distinct. Existing package fields are
# only bounding boxes, so this is intentionally not the full package-body gate.
envelope=box(center['x']-6.95/2,center['y']-5/2,center['x']+6.95/2,center['y']+5/2);near=[]
for q in r:
 if q['type']=='pcb_component' and q['pcb_component_id']!=cid and q['layer']==layer:
  z=box(q['center']['x']-q['width']/2,q['center']['y']-q['height']/2,q['center']['x']+q['width']/2,q['center']['y']+q['height']/2);gap=envelope.distance(z)
  if gap<.15:near.append(dict(id=q['pcb_component_id'],gapMm=gap))
unchanged=[q for q in old if q['type'] in ['pcb_board','pcb_hole'] or q['type'] in ['pcb_trace','pcb_via'] and q.get('net_name','').startswith('DDR_') or q['type'] in ['pcb_smtpad','pcb_port'] and q.get('pcb_component_id') in ['pcb_component_0','pcb_component_1','pcb_component_2','pcb_component_3'] or q['type']=='pcb_smtpad' and q.get('pcb_component_id') in ['pcb_component_adv_U_HDMI_ADV','pcb_component_adv_U_VIDEO_ISO']];lookup={(q['type'],q.get(q['type']+'_id')):q for q in r};assert all(lookup.get((q['type'],q.get(q['type']+'_id')))==q for q in unchanged);here=Path(__file__).resolve().parent;spec=importlib.util.spec_from_file_location('ddr',here.parents[2]/'source/pipeline/module/ddr/check-reference-revision.py');d=importlib.util.module_from_spec(spec);spec.loader.exec_module(d);d.check(r);receipt=dict(approvedDdrLedgerPassed=True,nativeSha256=hashlib.sha256(gzip.decompress((a.directory/'native-floorplan.circuit.json.gz').read_bytes())).hexdigest(),center=center,side=layer,allEightPadAndPortMapsVerified=True,manufacturerBodyMaxMm=[3.98,5.0],envelopeIncludingExistingLandsMm=[6.95,5.0],reportedOtherFootprintEnvelopeFindings=near,protectedOriginalAndFixedIcRecordsUnchanged=len(unchanged),fullBodyGatePassed=False,manufacturingHold=True);(a.directory/'carrier-placement-postcheck.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2));raise SystemExit(bool(near))
