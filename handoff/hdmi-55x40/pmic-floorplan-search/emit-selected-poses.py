#!/usr/bin/env python3
"""Emit an explicit placement proposal, never edit native or source records."""
import argparse,pathlib,json,gzip,hashlib
p=argparse.ArgumentParser();p.add_argument('native',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args();raw=gzip.decompress(a.native.read_bytes());assert hashlib.sha256(raw).hexdigest()=='8e7deae0f92fe9152d22b1a14088e6738e155ceba486d223dd8f4ff8834b87d3';c=json.loads(raw);src={q['source_component_id']:q for q in c if q['type']=='source_component'};parts=[]
for q in c:
 if q['type']!='pcb_component':continue
 ref=src[q['source_component_id']]['name'];x,y=q['center']['x'],q['center']['y']
 if ref=='U_PMIC' or ref.startswith(('C_PMIC_','L_PMIC')):
  parts.append(dict(ref=ref,pcbComponentId=q['pcb_component_id'],sourceComponentId=q['source_component_id'],oldCenterMm=[x,y],newCenterMm=[43.2-x-1.4,2-y+5.5],oldRotationDeg=q['rotation'],newRotationDeg=(q['rotation']+180)%360,oldLayer=q['layer'],newLayer=q['layer'],transform='180deg about(21.6,1),then(-1.4,+5.5)'))
 elif ref=='C_BULK_CORE1':parts.append(dict(ref=ref,pcbComponentId=q['pcb_component_id'],sourceComponentId=q['source_component_id'],oldCenterMm=[x,y],newCenterMm=[x,y],oldRotationDeg=q['rotation'],newRotationDeg=(q['rotation']+180)%360,oldLayer=q['layer'],newLayer='bottom',transform='sideflip+relative180deg; preserve all global pad/port XY and net identities'))
assert len(parts)==22
r=dict(nativeSha256=hashlib.sha256(raw).hexdigest(),scriptSha256=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),scope=__doc__,proposedParts=parts,additionalFixedRefsNeedRelocationOrLocalCohortAdjustment=['C_BULK_MPU','C_LS_CT','C_LS_IN','R_GLOBAL_EN','R_PU_GPIO2','R_PU_GPIO3','R_PU_ID_SC','R_PU_SDA0','R_PU_WAKE','U_CM4_PG3','U_LS'],preferredAdjustment='Keep C_BULK_MPU fixed and adjust colliding C_PMIC_LDO2 within moved cohort instead',actualNativeEdited=False,allPlacementPassed=False,manufacturingApproval=False)
a.output.write_text(json.dumps(r,indent=2)+'\n');print('Emitted22 explicit proposed poses; no native edited')
