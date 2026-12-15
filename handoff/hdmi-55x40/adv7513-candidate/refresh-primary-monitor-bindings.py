#!/usr/bin/env python3
"""Rebind all frozen8-channel endpoint identities to the actual common native; never route by old coordinates."""
import argparse,gzip,hashlib,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('native',type=Path);p.add_argument('manifest',type=Path);p.add_argument('output',type=Path);p.add_argument('--expected-sha256',required=True);a=p.parse_args();sha=lambda b:hashlib.sha256(b).hexdigest();canonical=lambda q:json.dumps(q,sort_keys=True,separators=(',',':')).encode();raw=gzip.decompress(a.native.read_bytes());assert sha(raw)==a.expected_sha256;r=json.loads(raw);original=json.loads(a.manifest.read_bytes());q=json.loads(a.manifest.read_bytes());sp={z['source_port_id']:z for z in r if z['type']=='source_port'};pp={z['pcb_port_id']:z for z in r if z['type']=='pcb_port'};pads=[z for z in r if z['type']=='pcb_smtpad'];nets={z['subcircuit_connectivity_map_key']:z['name'] for z in r if z['type']=='source_net' and z.get('subcircuit_connectivity_map_key')};changed=[];count=0

def walk(z):
 global count
 if isinstance(z,list):return [walk(v) for v in z]
 if not isinstance(z,dict):return z
 if 'sourcePortId' in z and 'pcbPorts' in z and 'smtPads' in z:
  source=sp[z['sourcePortId']];assert sha(canonical(source))==z['intendedSourcePortSha256'];assert nets[source['subcircuit_connectivity_map_key']]==z['intendedNet'];ports=[v for v in pp.values() if v['source_port_id']==z['sourcePortId']];land=[v for v in pads if v.get('pcb_port_id')in{u['pcb_port_id']for u in ports}];assert ports and land;result=dict(z);result['actualNativeSourcePortSha256']=sha(canonical(source));result['physicalBasis']='actual_common_native';result['pcbPorts']=[dict(id=v['pcb_port_id'],sha256=sha(canonical(v)),x=v['x'],y=v['y'],layers=v['layers'])for v in ports];result['smtPads']=[dict(id=v['pcb_smtpad_id'],sha256=sha(canonical(v)),geometry={k:v[k]for k in['x','y','width','height','radius','shape','layer','ccw_rotation','corner_radius']if k in v})for v in land];count+=1
  if result['pcbPorts']!=z['pcbPorts']or result['smtPads']!=z['smtPads']:changed.append(dict(component=z['component'],pin=z['authoredPinName'],sourcePortId=z['sourcePortId'],oldPhysical=z['pcbPorts'],newPhysical=result['pcbPorts']))
  return result
 return {k:walk(v)for k,v in z.items()}
q=walk(q);assert len(q['bindings'])==8
for v in q['bindings'].values():assert sha(canonical(sp[v['monitorInputSourcePortId']]))==v['monitorInputSha256'];assert v['requiredPhysicalTap']['sourcePortId']==v['requiredPhysicalTapSourcePortId'];assert not v['kelvinRoutingImplemented']
q.update(basisNativeSha256=sha(raw),originalPhysicalBasisNativeSha256=original['basisNativeSha256'],originalBindingManifestSha256=sha(a.manifest.read_bytes()),rebindProducerSha256=sha(Path(__file__).read_bytes()),refreshedEndpointInstances=count,changedEndpointInstances=changed,allSourcePortIdentitiesAndIntendedNetContractsUnchanged=True,physicalRoutingImplemented=False,manufacturingApproval=False);a.output.write_text(json.dumps(q,indent=2)+'\n');print('refreshed',count,'changed instances',len(changed))
