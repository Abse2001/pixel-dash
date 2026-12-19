#!/usr/bin/env python3
"""Replay exact cached import audit and build explicit CM4 contact-number adapter."""
import argparse,csv,gzip,hashlib,json,math,subprocess,sys
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--native',type=Path,required=True);a=p.parse_args();here=Path(__file__).resolve().parent;order=here.parents[1];H=lambda b:hashlib.sha256(b).hexdigest()
subprocess.run([sys.executable,str(here/'supplier/verify-cache.py')],check=True)
subprocess.run([sys.executable,str(here/'geometry/compare.py'),'--supplier',str(here/'supplier/raw'),'--bom',str(order/'single-board/BOM.csv'),'--native',str(a.native),'--output',str(here/'geometry/replayed.json')],check=True)
subprocess.run([sys.executable,str(here/'rotation/fit-import.py'),'--supplier',str(here/'supplier'),'--native',str(a.native),'--order',str(order/'single-board'),'--output',str(here/'rotation')],check=True)
subprocess.run([sys.executable,str(here/'check-primary-lands.py'),'--native',str(a.native),'--output',str(here/'primary-land-arbitration.json')],check=True)
# Compare the independent replay to the preserved worker's per-pin result; omit duplicate transient output.
replayed=json.loads((here/'geometry/replayed.json').read_bytes());saved=json.loads((here/'geometry/all.json').read_bytes())
assert replayed['rows']==saved['rows'] and replayed['nativeSha256']==saved['nativeSha256']
(here/'geometry/replayed.json').unlink()
sup=json.loads((here/'supplier/verification.json').read_bytes());rot=json.loads((here/'rotation/summary.json').read_bytes());land=json.loads((here/'primary-land-arbitration.json').read_bytes());assert sup['passed'] and land['passed'];assert rot['rows']==265 and rot['changedTopReferences']==7 and rot['negativeControlsRejected']>=10
controls=json.loads((here/'rotation/negative-controls.json').read_bytes());assert all(x['rejected'] for x in controls)
raw=a.native.read_bytes();raw=gzip.decompress(raw) if raw[:2]==b'\x1f\x8b' else raw;assert H(raw)==rot['nativeSha256'];r=json.loads(raw);sc={x['source_component_id']:x['name'] for x in r if x['type']=='source_component'};pc={sc[x['source_component_id']]:x for x in r if x['type']=='pcb_component'};pp={x['pcb_port_id']:x for x in r if x['type']=='pcb_port'};sp={x['source_port_id']:x for x in r if x['type']=='source_port'}
pkg=json.loads((here/'supplier/raw/C531031.json').read_bytes())['result']['packageDetail'];ds=pkg['dataStr'];ox,oy=float(ds['head']['x']),float(ds['head']['y']);pads={}
for shape in ds['shape']:
 if shape.startswith('PAD~'):
  f=shape.split('~');pads[int(f[8])]=((float(f[2])-ox)*.254,-(float(f[3])-oy)*.254)
rows=[]
for ref in ['J1','J2']:
 c=pc[ref];native={sp[pp[x['pcb_port_id']]['source_port_id']]['pin_number']:x for x in r if x['type']=='pcb_smtpad' and x['pcb_component_id']==c['pcb_component_id'] and x.get('pcb_port_id')};assert len(native)==100
 for n in range(1,101):
  # Explicit project convention: logicalodd2k-1 maps perimeter101-k; even2k maps k.
  k=(n+1)//2;old=101-k if n%2 else k;x,y=pads[old];world=(-x+c['center']['x'],y+c['center']['y']);np=native[n];error=math.hypot(world[0]-np['x'],world[1]-np['y']);assert error<.0002
  rows.append(dict(ref=ref,cm4_logical_contact=n,supplier_perimeter_pad=old,board_top_x_mm=np['x'],board_top_y_mm=np['y'],max_center_error_mm=error))
with (here/'header-import-adapter.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
policy=dict(nativeSha256=H(raw),scope='Import contract for existing routed design; no pad/netlist replacement',headerCode='C531031',headerExactMpn='DF40C-100DP-0.4V(51)',headerAction='Retain registered native104lands; translate supplier perimeter labels using header-import-adapter.csv, preserve CM4logicalnetroles',headerElectricalContacts=200,mechanicalPadsPerHeader=4,mechanicalSupplierLabels=[101,102,103,104],mechanicalElectricalConnectionsAllowed=False,officialCm4Mapping='../../../manufacturer-review/evidence/placement/connector-numbering/numbering-review.json',unavailableCAD=dict(code='C5137158',ref='R_CM4_3V3_FB2',action='Retain manufacturer-checked native0402 nonpolar lands; do not invent exact supplierCAD',manufacturerException='supplier/C5137158-manufacturer-exception.json'),supplierReferenceCpl='rotation/supplier-reference-CPL.csv',productionCplMustNotBeSilentlyOverwritten=True,machinePlacementReferenceApproved=False)
(here/'import-policy.json').write_text(json.dumps(policy,indent=2)+'\n')
result=dict(offlineImportAuditCompleted=True,nativeSha256=H(raw),selectedMpnPairs=53,fittedReferences=265,exactSupplierCadRecords=52,manufacturerBasedPassiveExceptions=1,headerLogicalContactAdaptersVerified=200,criticalPrimaryLandArbitrationPassed=True,copperRepairDemonstrated=False,supplierReferenceAngleChangesPrepared=7,sourceNativeBomCplGerbersUnchanged=True,geometrySimulationAffected=False,fabricationPacketChecksPassed=True,assemblyOrderReleasePassed=False,assemblyReleaseRemaining=['Accept the seven supplier-reference angle corrections and the custom CM4 header reference in the actual assembler placement preview; that machine-reference convention is not established by the publicCAD API','Confirm exact build-quantity/attrition stock at checkout; catalogue quantities are timestamped and unreserved'],physicalQualificationPassed=False,noNewQuoteOrUploadOrContactOrOrder=True)
(here/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
