#!/usr/bin/env python3
"""Fail-closed AUX300 logical source projection. Does NOT validate physical copper."""
import argparse,gzip,hashlib,json,pathlib,re
p=argparse.ArgumentParser(description=__doc__);p.add_argument('native',type=pathlib.Path);p.add_argument('--expected-sha256',required=True);p.add_argument('--out',type=pathlib.Path,required=True);a=p.parse_args()
raw=a.native.read_bytes();raw=gzip.decompress(raw) if raw[:2]==b'\x1f\x8b' else raw
sha=hashlib.sha256(raw).hexdigest();fail=[]
assert re.fullmatch('[0-9a-f]{64}',a.expected_sha256) and sha==a.expected_sha256,'Native expected digest mismatch'
n=json.loads(raw);parents={}
def find(x):
 parents.setdefault(x,x)
 if parents[x]!=x:parents[x]=find(parents[x])
 return parents[x]
def union(xs):
 if not xs:return
 root=find(xs[0])
 for x in xs[1:]:parents[find(x)]=root
for q in n:
 k=q.get('subcircuit_connectivity_map_key')
 if q['type'] in ['source_net','source_port']:
  ident=q[q['type']+'_id'];find(ident)
  if k:union([ident,'key:'+k])
 if q['type']=='source_trace':
  ids=q.get('connected_source_port_ids',[])+q.get('connected_source_net_ids',[])
  if k:ids=ids+['key:'+k]
  union(ids)
components={q['name']:q for q in n if q['type']=='source_component'}
ports={}
for q in n:
 if q['type']=='source_port':
  name=next((s['name'] for s in components.values() if s['source_component_id']==q['source_component_id']),None)
  key=(name,str(q.get('pin_number')))
  if key in ports:fail.append('duplicateport '+str(key))
  ports[key]=q
netroots={}
for q in n:
 if q['type']=='source_net':netroots.setdefault(q['name'],set()).add(find(q['source_net_id']))
def port(name,pin):
 q=ports.get((name,str(pin)))
 if not q:raise ValueError('missingport '+name+'.'+str(pin))
 return find(q['source_port_id'])
def require(name,pin,net):
 if net not in netroots or len(netroots[net])!=1:raise ValueError('missingorunboundnet '+net)
 if port(name,pin)!=next(iter(netroots[net])):fail.append(name+'.'+str(pin)+' not '+net)
try:
 b=json.loads(pathlib.Path(__file__).with_name('source-binding.json').read_text())
 for name in b['retireComponents']:
  if name in components:fail.append('retiredcomponentstillpresent '+name)
 for name,mpn in [('U_AUX_EFUSE','TPS259470LRPWR'),('U_CARRIER_LIMIT','TPS2553DBVR'),('U_CM4_3V3_PRECISE','TPS62824ADMQR')]:
  if components.get(name,{}).get('manufacturer_part_number')!=mpn:fail.append('missing/wrongMPN '+name)
 for name,ps in b['moveFromCM4_3V3ToLimited'].items():
  for pin in ps:require(name,int(pin[3:]),'CARRIER_3V3_LIMITED')
 require('U_AUX_EFUSE',5,'AUX5V_IN');require('U_AUX_EFUSE',6,'VIN_5V');require('U_CARRIER_LIMIT',1,'CM4_3V3');require('U_CARRIER_LIMIT',3,'GPIO_IO');require('U_CARRIER_LIMIT',6,'CARRIER_3V3_LIMITED');require('U_ADV_1V8',6,'CM4_3V3')
 isolated=[]
 for pin in [77,79,81,83,85,87,88,90]:
  root=port('J1',pin);isolated.append(root)
  members=[(name,num) for (name,num),q in ports.items() if find(q['source_port_id'])==root]
  if members!=[('J1',str(pin))]:fail.append('carrierpadnotisolated '+str(pin)+' '+str(members))
 if len(set(isolated))!=len(isolated):fail.append('isolatedpadssharelogicalnet')
except (KeyError,ValueError) as e:fail.append(str(e))
r=dict(nativeSha256=sha,logicalSourceOnly=True,physicalCopperQualified=False,manufacturingReady=False,failures=fail,passSourceBinding=not fail)
a.out.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r));raise SystemExit(bool(fail))
