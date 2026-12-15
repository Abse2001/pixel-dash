#!/usr/bin/env python3
"""Held original-MS trial: twelve passive translations and two reviewed order corrections.

All original traces, vias, pours, drills, board and logical ports are preserved.
This placement-only trial may have opens/shorts requiring explicit local repair.
It is not a release candidate or a claim of retained connectivity.
"""
import argparse,copy,gzip,hashlib,json,math,re
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest();C=lambda q:json.dumps(q,sort_keys=True,separators=(',',':')).encode()
POSES={'R_HDMI_SCL_PU':[-13.5,-18.65],'C_PMIC_OUT3':[20.45,-7.3],'R_GLOBAL_EN':[21.4,10.55],'R_PU_RUN_PG':[16.1,-9.3],'C_CM4_3V3_IN':[-18.1,13.8],'C_CM4_1V8_IN':[-19.3,19.0],'C_CM4_1V8_OUT':[-17.1,19.15],'R_CM4_1V8_FB1':[-20.,14.65],'C_CPU_COLD':[-.75,-13.6],'C_HDMI_1V2_IN':[-25.35,-8.5],'C_HDMI_3V3_OUT':[-25.6,-9.8],'C_HDMI_3V3_IN':[-26.55,-12.75]}
ALLOWED_TYPES={'pcb_component','pcb_port','pcb_smtpad','pcb_solder_paste','pcb_silkscreen_path','pcb_courtyard_outline','cad_component','pcb_component_missing_courtyard_warning'}
def translate(row,dx,dy):
 out=copy.deepcopy(row);t=row['type'];assert t in ALLOWED_TYPES
 if t=='pcb_component_missing_courtyard_warning':return out
 if 'x'in out:out['x']+=dx;out['y']+=dy
 for key in ['center','footprint_origin','position']:
  if key in out:out[key]['x']+=dx;out[key]['y']+=dy
 for key in ['route','outline']:
  if key in out:
   for v in out[key]:v['x']+=dx;v['y']+=dy
 if t=='pcb_component':
  for key,delta in [('display_offset_x',dx),('display_offset_y',dy)]:
   if key in out:
    assert re.fullmatch(r'-?[0-9.]+mm',out[key]);out[key]=str(float(out[key][:-2])+delta)+'mm'
 return out
def build(raw,contract):
 assert H(raw)=='957df71c175f9c67d2dd97b512df4e80b8bfc953c6a9f40359ce383131d4fbd8'
 rows=json.loads(raw);out=copy.deepcopy(rows);sources={q['source_component_id']:q for q in rows if q['type']=='source_component'};pcs={sources[q['source_component_id']]['name']:q for q in rows if q['type']=='pcb_component'}
 assert H(C([q for q in rows if q['type']=='source_component']))==contract['completeSourceComponentProjectionSha256']
 assert len(contract['operations'])==2
 for op in contract['operations']:
  q=sources[op['sourceComponentId']];assert q==op['before']and H(C(q))==op['beforeSourceSha256']
  ports=[q for q in rows if q['type']=='source_port'and q['source_component_id']==op['sourceComponentId']]
  pc=pcs[op['reference']];physical=[q for q in rows if q.get('pcb_component_id')==pc['pcb_component_id']and q['type'].startswith('pcb_')]
  assert H(C(ports))==op['sourcePortsSha256']and H(C(physical))==op['ownedPhysicalSha256']
  assert {k for k in set(op['before'])|set(op['after'])if op['before'].get(k)!=op['after'].get(k)}=={'manufacturer_part_number','supplier_part_numbers'}
 shifts={};ledger=[]
 for ref,(x,y)in POSES.items():
  assert ref.startswith(('C_','R_'));pc=pcs[ref];dx=x-pc['center']['x'];dy=y-pc['center']['y'];assert 0<math.hypot(dx,dy)<.35
  shifts[pc['pcb_component_id']]=(ref,dx,dy)
  ledger.append(dict(reference=ref,sourceComponentId=pc['source_component_id'],oldCenterMm=[pc['center']['x'],pc['center']['y']],newCenterMm=[x,y],deltaMm=[dx,dy],angleAndSideUnchanged=True,ownedBeforeSha256=H(C([q for q in rows if q.get('pcb_component_id')==pc['pcb_component_id']]))))
 sourceOps={q['sourceComponentId']:q for q in contract['operations']};changes=[]
 for i,q in enumerate(rows):
  if q.get('pcb_component_id')in shifts:
   _,dx,dy=shifts[q['pcb_component_id']];out[i]=translate(q,dx,dy)
  if q['type']=='source_component'and q['source_component_id']in sourceOps:out[i]=copy.deepcopy(sourceOps[q['source_component_id']]['after'])
  if out[i]!=q:changes.append(dict(type=q['type'],id=q.get(q['type']+'_id'),beforeSha256=H(C(q)),afterSha256=H(C(out[i]))))
 assert len(out)==len(rows)
 frozenTypes={'pcb_trace','pcb_via','pcb_copper_pour','pcb_hole','pcb_plated_hole','pcb_board','source_port','source_trace','source_net'}
 assert [q for q in rows if q['type']in frozenTypes]==[q for q in out if q['type']in frozenTypes]
 for ref in ['U1','U_DDR','J1','J2','U_HDMI']:
  if ref in pcs:
   pc=pcs[ref];assert [q for q in rows if q.get('pcb_component_id')==pc['pcb_component_id']]==[q for q in out if q.get('pcb_component_id')==pc['pcb_component_id']]
 return out,dict(producerSha256=H(Path(__file__).read_bytes()),basisNativeSha256=H(raw),passiveTranslations=ledger,sourceOrderOperations=contract['operations'],changedRecords=changes,allOriginalTracesViasPoursDrillsAndBoardUnchanged=True,allLogicalPortsTracesNetsUnchanged=True,allChipAndConnectorPhysicalRowsUnchanged=True,
  stage='HELD placement-only trial before local copper/connectivity repair',nativeConnectivityPassed=False,manufacturingHold=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('original',type=Path);p.add_argument('sourceOperations',type=Path);p.add_argument('output',type=Path);a=p.parse_args();raw=a.original.read_bytes();contract=json.loads(a.sourceOperations.read_bytes());assert contract['basisNativeSha256']==H(raw)
 assert not a.output.exists();a.output.mkdir(parents=True);out,receipt=build(raw,contract);b=(json.dumps(out,separators=(',',':'))+'\n').encode();receipt.update(nativeSha256=H(b),sourceOperationsSha256=H(a.sourceOperations.read_bytes()),recordCount=len(out));(a.output/'candidate.circuit.json').write_bytes(b);(a.output/'candidate.circuit.json.gz').write_bytes(gzip.compress(b,mtime=0));(a.output/'translation-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps({k:receipt[k]for k in ['nativeSha256','recordCount','allOriginalTracesViasPoursDrillsAndBoardUnchanged','manufacturingHold']}))
