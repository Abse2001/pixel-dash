#!/usr/bin/env python3
"""Audit explicit original-MS order corrections; emit SOURCE-ONLY proposal, never native."""
import argparse,copy,gzip,hashlib,json,math
from pathlib import Path
HERE=Path(__file__).resolve().parent
FACTS_SHA256='f5a75c78aa4bd8250f0e861ff4c94ce314ef692226b1ff34b0a051ca3559a7d7'
OPERATIONS_SHA256='a5217de9385bf17c072c5db9042acf4db8215655fe6604e02301ffad458bc4c7'
def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(q):return sha(json.dumps(q,sort_keys=True,separators=(',',':')).encode())
def pinned(name,expected):
 b=(HERE/name).read_bytes()
 if sha(b)!=expected:raise ValueError('Reviewed contract digest mismatch: '+name)
 return json.loads(b)
def audit(rows,facts,contract):
 src={q['source_component_id']:q for q in rows if q['type']=='source_component'}
 if canonical([q for q in rows if q['type']=='source_component'])!=contract['completeSourceComponentProjectionSha256']:raise ValueError('Authored source projection changed')
 pcs={q['source_component_id']:q for q in rows if q['type']=='pcb_component'}
 for ref,f in facts['facts'].items():
  s=src[f['sourceComponentId']];c=pcs[f['sourceComponentId']]
  if s['name']!=ref or s['manufacturer_part_number']!=f['exactMpn'] or canonical(s)!=f['sourceComponentSha256']:raise ValueError('Exact source identity mismatch: '+ref)
  ports=[q for q in rows if q['type']=='source_port'and q.get('source_component_id')==s['source_component_id']]
  physical=[q for q in rows if q.get('pcb_component_id')==c['pcb_component_id']and q['type'].startswith('pcb_')]
  if canonical(ports)!=f['sourcePortsSha256'] or canonical(physical)!=f['ownedPhysicalSha256']:raise ValueError('Owned source functions/physical footprint changed: '+ref)
  if len(ports)!=f['pinCount']:raise ValueError('Pin-count mismatch')
  if ref in ['C_LS_CT','R_CM4_3V3_FB1','R_CM4_3V3_FB2']:
   nominal=f['nominal'];field='capacitance'if ref=='C_LS_CT'else'resistance';want=nominal['capacitanceF']if field=='capacitance'else nominal['resistanceOhm']
   if s.get(field)!=want:raise ValueError('Nominal value mismatch: '+ref)
   sp={str(q['pin_number']):q for q in ports};pp={q['source_port_id']:q for q in rows if q['type']=='pcb_port'};a=pp[sp['1']['source_port_id']];b=pp[sp['2']['source_port_id']];dx=b['x']-a['x'];dy=b['y']-a['y'];t=math.radians(-c.get('rotation',0));x=dx*math.cos(t)-dy*math.sin(t);y=dx*math.sin(t)+dy*math.cos(t);x=-x if c['layer']=='bottom'else x
   if abs(y)>1e-8 or abs(x)<.1:raise ValueError('Passive terminal/body axis mismatch')
 out=copy.deepcopy(rows)
 for op in contract['operations']:
  matches=[q for q in out if q['type']=='source_component'and q['source_component_id']==op['sourceComponentId']]
  if len(matches)!=1 or canonical(matches[0])!=op['beforeSourceSha256'] or matches[0]!=op['before']:raise ValueError('Before-source guard failed')
  after=op['after'];keys={k for k in set(after)|set(matches[0])if after.get(k)!=matches[0].get(k)}
  if keys!={'manufacturer_part_number','supplier_part_numbers'}:raise ValueError('Operation exceeds two explicitly reviewed fields')
  matches[0].clear();matches[0].update(after)
 changed=[(a,b)for a,b in zip(rows,out)if a!=b]
 if len(changed)!=2 or any(a['type']!='source_component'for a,b in changed):raise ValueError('Unexpected operation scope')
 return [q for q in out if q['type'].startswith('source_')],{'sourceRecordsChanged':2,'sourcePortsAndAllPhysicalRowsUnchanged':True,'activeCatalogueChanged':False,'sourceCorrectionAdopted':False,'manufacturingApproval':False}
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('native',type=Path);p.add_argument('source_proposal',type=Path);p.add_argument('receipt',type=Path);a=p.parse_args();raw=a.native.read_bytes();raw=gzip.decompress(raw)if raw[:2]==b'\x1f\x8b'else raw;facts=pinned('identity-and-body-facts.json',FACTS_SHA256);contract=pinned('guarded-source-operations.json',OPERATIONS_SHA256)
 if sha(raw)!=contract['basisNativeSha256']:raise ValueError('Wrong original native digest')
 rows=json.loads(raw);source,report=audit(rows,facts,contract);neg=[]
 for label,mutate in [('wrong_source_order',lambda r:r[next(i for i,q in enumerate(r)if q.get('name')=='U_EXTRST')].update(manufacturer_part_number='TPS3808G01DBVR')),('changed_nominal',lambda r:r[next(i for i,q in enumerate(r)if q.get('name')=='R_CM4_3V3_FB1')].update(resistance=16000)),('swapped_functional_source_pin',lambda r:r[next(i for i,q in enumerate(r)if q['type']=='source_port'and q.get('source_component_id')=='source_component_168')].update(subcircuit_connectivity_map_key='WRONG_NET')),('shifted_owned_land',lambda r:r[next(i for i,q in enumerate(r)if q['type']=='pcb_smtpad'and q.get('pcb_component_id')==next(z['pcb_component_id']for z in r if z['type']=='pcb_component'and z.get('source_component_id')=='source_component_166'))].update(x=99))]:
  bad=copy.deepcopy(rows);mutate(bad)
  try:audit(bad,facts,contract)
  except ValueError as e:neg.append({'control':label,'rejected':True,'reason':str(e)})
  else:raise ValueError('Negative accepted: '+label)
 if a.source_proposal.exists()or a.receipt.exists():raise ValueError('Refusing overwrite')
 b=(json.dumps(source,indent=2)+'\n').encode();report.update(nativeSha256=sha(raw),sourceOnlyProposalSha256=sha(b),producerSha256=sha(Path(__file__).read_bytes()),factsSha256=FACTS_SHA256,operationsSha256=OPERATIONS_SHA256,sourceRecordCount=len(source),negativeControls=neg,nativeOutputPermitted=False);a.source_proposal.write_bytes(b);a.receipt.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
if __name__=='__main__':main()
