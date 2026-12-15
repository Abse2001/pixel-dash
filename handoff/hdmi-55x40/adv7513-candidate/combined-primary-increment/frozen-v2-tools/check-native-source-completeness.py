#!/usr/bin/env python3
"""Fail closed on unplaced sources, incoherent ports and caller-created land exemptions."""
import argparse,json
from pathlib import Path
from native_gate_common import digest,review_contract,body_catalog,canonical
p=argparse.ArgumentParser(description=__doc__);p.add_argument('manifest',type=Path);p.add_argument('output',type=Path);a=p.parse_args();m=json.loads(a.manifest.read_bytes());raw=Path(m['native']).read_bytes();sha=digest(raw);errors=[];unplaced=[];review=None
try:
 if sha!=m['nativeSha256']:raise ValueError('Native digest mismatch')
 rows=json.loads(raw);review=review_contract(m,rows,sha)
 sources={};pcs={};sp={};pp={}
 for kind,key,target in [('source_component','source_component_id',sources),('pcb_component','pcb_component_id',pcs),('source_port','source_port_id',sp),('pcb_port','pcb_port_id',pp)]:
  for q in rows:
   if q['type']!=kind:continue
   if q.get(key) in target or not q.get(key):errors.append({'reason':'Missing/duplicate record identity','type':kind,'id':q.get(key)})
   target[q.get(key)]=q
 if not sources or sum(q['type']=='pcb_board' for q in rows)!=1:errors.append({'reason':'Nonempty source graph and exactly one physical board required'})
 bysource={sid:[] for sid in sources};virtual={q['sourceComponentId'] for q in review['virtualSources']}
 for cid,c in pcs.items():
  sid=c.get('source_component_id')
  if sid not in sources:errors.append({'reason':'PCB component without authored source','id':cid})
  else:bysource[sid].append(cid)
 for sid,s in sources.items():
  count=len(bysource[sid])
  if sid in virtual:
   if count:errors.append({'reason':'Reviewed virtual source unexpectedly placed','source':sid})
  elif count!=1:
   item={'sourceComponentId':sid,'reference':s.get('name'),'physicalComponentCount':count};unplaced.append(item);errors.append({'reason':'Every physical source requires exactly one PCB component',**item})
 bound=set()
 for pid,q in pp.items():
  source=sp.get(q.get('source_port_id'));pc=pcs.get(q.get('pcb_component_id'))
  if source is None or pc is None or source.get('source_component_id')!=pc.get('source_component_id'):errors.append({'reason':'PCB/source port owner mismatch','pcbPortId':pid})
  else:bound.add(q['source_port_id'])
 for sid,q in sp.items():
  if q.get('source_component_id') not in sources:errors.append({'reason':'Source port owner unavailable','sourcePortId':sid})
  elif q['source_component_id'] not in virtual and sid not in bound:errors.append({'reason':'Physical source port lacks PCB port','sourcePortId':sid,'reference':sources[q['source_component_id']].get('name'),'pin':q.get('name')})
 catalog=body_catalog();anchors=catalog['archivedMetadataAnchors'];exempt_ports=[];land_ports={q.get('pcb_port_id') for q in rows if q['type'] in ('pcb_smtpad','pcb_plated_hole')}
 for pid,q in pp.items():
  c=pcs.get(q.get('pcb_component_id'));source=sp.get(q.get('source_port_id'))
  if c is None or source is None:continue
  sid=source['source_component_id'];entry=anchors.get(sid);s=sources.get(sid)
  if entry and s and canonical(s)==entry['sourceComponentSha256'] and canonical(c)==entry['pcbComponentSha256']:exempt_ports.append(pid)
  elif pid not in land_ports:errors.append({'reason':'Physical PCB port lacks a land','pcbPortId':pid,'reference':sources.get(sid,{}).get('name')})
 mechanical=[]
 for q in rows:
  if q['type']!='pcb_smtpad':continue
  owner=pcs.get(q.get('pcb_component_id'));source=sources.get(owner.get('source_component_id')) if owner else None;exemption=catalog['archivedMechanicalLands'].get(q.get('pcb_smtpad_id'))
  if exemption and source and not q.get('pcb_port_id') and canonical(q)==exemption['padSha256'] and canonical(source)==exemption['sourceComponentSha256']:mechanical.append(q['pcb_smtpad_id']);continue
  if owner is None or q.get('pcb_port_id') not in pp or pp[q['pcb_port_id']]['pcb_component_id']!=q['pcb_component_id']:errors.append({'reason':'Pad/component/port owner mismatch','pad':q.get('pcb_smtpad_id')})
except (KeyError,ValueError,TypeError,OSError) as e:errors.append({'reason':str(e)})
r={'gateVersion':2,'nativeSha256':sha,'checkerSha256':digest(Path(__file__).read_bytes()),'sharedContractCheckerSha256':digest(Path(__file__).with_name('native_gate_common.py').read_bytes()),'reviewContract':review,'sourceComponentCount':len(sources) if 'sources' in locals() else None,'pcbComponentCount':len(pcs) if 'pcs' in locals() else None,'archivedMechanicalPadExemptions':mechanical if 'mechanical' in locals() else [],'archivedMetadataPortExemptions':exempt_ports if 'exempt_ports' in locals() else [],'unplacedOrMultiplyPlaced':unplaced,'failures':errors,'passed':not errors,'manufacturingApproval':False,'scope':__doc__};a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2));raise SystemExit(bool(errors))
