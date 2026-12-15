#!/usr/bin/env python3
"""Separate incomplete AUX300 increment; retire old buck and physically isolate J1 power pads."""
import argparse,copy,gzip,hashlib,importlib.util,json
from pathlib import Path
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union
p=argparse.ArgumentParser();p.add_argument('native',type=Path);p.add_argument('fragment',type=Path);p.add_argument('contract',type=Path);p.add_argument('pads',type=Path);p.add_argument('output',type=Path);p.add_argument('--base-native',type=Path,default=Path('/workspace/hdmi-exact/restored/layout-zero-clearance.circuit.json'));a=p.parse_args();sha=lambda b:hashlib.sha256(b).hexdigest();raw=gzip.decompress(a.native.read_bytes());r=json.loads(raw);fb=a.fragment.read_bytes();fc=json.loads(a.contract.read_bytes());assert sha(fb)==fc['sha256'];binding=json.loads((a.fragment.parent/'source-binding.json').read_bytes());assert binding['fragmentSha256']==sha(fb);f=json.loads(fb);old=copy.deepcopy(r)
retired_names={'U_CM4_3V3','L_CM4_3V3','C_CM4_3V3_IN','C_CM4_3V3_OUT','R_CM4_3V3_FB1','R_CM4_3V3_FB2'};sc={q['source_component_id']:q['name'] for q in r if q['type']=='source_component'};retired_s={sid for sid,n in sc.items() if n in retired_names};retired_pc={q['pcb_component_id'] for q in r if q['type']=='pcb_component' and q['source_component_id'] in retired_s};retired_sp={q['source_port_id'] for q in r if q['type']=='source_port' and q['source_component_id'] in retired_s};retired_pp={q['pcb_port_id'] for q in r if q['type']=='pcb_port' and q['pcb_component_id'] in retired_pc};removed=[];out=[]
for q in r:
 retire=q.get('source_component_id') in retired_s or q.get('pcb_component_id') in retired_pc
 if q['type']=='pcb_trace':retire |= q.get('net_name') in ['CM4_FB3','CM4_SW3'] or any(v.get('start_pcb_port_id') in retired_pp or v.get('end_pcb_port_id') in retired_pp for v in q['route'])
 if q['type'] in ['pcb_copper_pour','pcb_via']:retire |= q.get('net_name') in ['CM4_FB3','CM4_SW3']
 if retire:removed.append((q['type'],q.get(q['type']+'_id')))
 else:out.append(q)
r=out
for q in r:
 if q['type']=='source_trace':q['connected_source_port_ids']=[v for v in q.get('connected_source_port_ids',[]) if v not in retired_sp]
existing={q['name']:q for q in r if q['type']=='source_net'};ids={};keys={}
for q in f:
 if q['type']=='source_net' and q['name'] in existing:ids[q['source_net_id']]=existing[q['name']]['source_net_id'];keys[q['subcircuit_connectivity_map_key']]=existing[q['name']]['subcircuit_connectivity_map_key']
for q in f:
 if q['type']=='source_net' and q['source_net_id'] in ids:continue
 q=copy.deepcopy(q)
 if q['type']=='source_net':q.setdefault('member_source_group_ids',[])
 for k,v in list(q.items()):
  if k=='subcircuit_connectivity_map_key':q[k]=keys.get(v,v)
  elif k=='source_net_id':q[k]=ids.get(v,v)
  elif k=='connected_source_net_ids':q[k]=[ids.get(x,x) for x in v]
 r.append(q)
# Retain exact J1 copper lands and physical port positions. Sever their old metal
# connections by cuts and separately rebind electrical source intent.
net_by_name={q['name']:q for q in r if q['type']=='source_net'};j1=next(k for k,v in sc.items() if v=='J1');sp={q['source_port_id']:q for q in r if q['type']=='source_port'};pp={q['pcb_port_id']:q for q in r if q['type']=='pcb_port'};rebound={};cuts={};disconnect=[77,79,81,83,85,87,88,90]
for pin in disconnect+[84,86]:
 port=next(q for q in r if q['type']=='source_port' and q['source_component_id']==j1 and q['pin_number']==pin);sid=port['source_port_id'];name=binding['isolatedCarrierPads'][str(pin)] if pin in disconnect else 'CARRIER_3V3_LIMITED'
 if name not in net_by_name:
  q=dict(type='source_net',source_net_id='source_net_aux300_'+name,name=name,subcircuit_id='subcircuit_source_group_1',subcircuit_connectivity_map_key='aux300_'+name,member_source_group_ids=[]);r.append(q);net_by_name[name]=q
 net=net_by_name[name];port['subcircuit_connectivity_map_key']=net['subcircuit_connectivity_map_key'];rebound[sid]=name
 for t in r:
  if t['type']=='source_trace' and sid in t.get('connected_source_port_ids',[]):t['connected_source_port_ids'].remove(sid)
 r.append(dict(type='source_trace',source_trace_id='source_trace_aux300_J1_'+str(pin),connected_source_port_ids=[sid],connected_source_net_ids=[net['source_net_id']],subcircuit_id='subcircuit_source_group_1',subcircuit_connectivity_map_key=net['subcircuit_connectivity_map_key']))
 pad=next(q for q in r if q['type']=='pcb_smtpad' and q.get('pcb_port_id') in pp and pp[q['pcb_port_id']]['source_port_id']==sid);g=box(pad['x']-pad['width']/2,pad['y']-pad['height']/2,pad['x']+pad['width']/2,pad['y']+pad['height']/2).buffer(.101);cuts.setdefault(pad['layer'],[]).append(g)
# Move all listed carrier-side loads onto the limited domain, with physical cuts
# at each old raw-rail pad. The following routes are intentionally still open.
for ref,pins in binding['moveFromCM4_3V3ToLimited'].items():
 if ref=='J1':continue
 sid=next(k for k,v in sc.items() if v==ref)
 for pname in pins:
  port=next(q for q in r if q['type']=='source_port' and q['source_component_id']==sid and q['name']==pname);pid=port['source_port_id'];net=net_by_name['CARRIER_3V3_LIMITED'];port['subcircuit_connectivity_map_key']=net['subcircuit_connectivity_map_key'];rebound[pid]='CARRIER_3V3_LIMITED'
  for t in r:
   if t['type']=='source_trace' and pid in t.get('connected_source_port_ids',[]):t['connected_source_port_ids'].remove(pid)
  r.append(dict(type='source_trace',source_trace_id='source_trace_aux300_rebind_'+pid,connected_source_port_ids=[pid],connected_source_net_ids=[net['source_net_id']],subcircuit_id='subcircuit_source_group_1',subcircuit_connectivity_map_key=net['subcircuit_connectivity_map_key']))
  pad=next(q for q in r if q['type']=='pcb_smtpad' and q.get('pcb_port_id') in pp and pp[q['pcb_port_id']]['source_port_id']==pid);g=box(pad['x']-pad['width']/2,pad['y']-pad['height']/2,pad['x']+pad['width']/2,pad['y']+pad['height']/2).buffer(.101);cuts.setdefault(pad['layer'],[]).append(g)
cutters={ly:unary_union(gs) for ly,gs in cuts.items()};out=[];cut_records=[]
for q in r:
 t=q['type'];changed=False
 if t=='pcb_trace':
  for u,v in zip(q['route'],q['route'][1:]):
   if u['route_type']==v['route_type']=='wire' and u['layer']==v['layer'] and u['layer'] in cutters and LineString([(u['x'],u['y']),(v['x'],v['y'])]).buffer(u['width']/2).intersects(cutters[u['layer']]):changed=True
  if changed:assert not q['net_name'].startswith('DDR_');cut_records.append((t,q[t+'_id']));continue
 elif t=='pcb_via' and any(ly in cutters and Point(q['x'],q['y']).buffer(q['outer_diameter']/2).intersects(cutters[ly]) for ly in q['layers']):
  assert not q['net_name'].startswith('DDR_');cut_records.append((t,q[t+'_id']));continue
 elif t=='pcb_copper_pour' and q['layer'] in cutters:
  z=q['brep_shape'];g=Polygon([(v['x'],v['y']) for v in z['outer_ring']['vertices']], [[(v['x'],v['y']) for v in h['vertices']] for h in z['inner_rings']]);after=g.difference(cutters[q['layer']])
  if not after.equals(g):
   cut_records.append((t,q[t+'_id']));pieces=[after] if after.geom_type=='Polygon' else list(after.geoms) if after.geom_type=='MultiPolygon' else []
   for i,h in enumerate(sorted(pieces,key=lambda h:(-h.area,h.bounds))):
    z=copy.deepcopy(q);z[t+'_id']=q[t+'_id']+('_auxsplit'+str(i) if i else '');z['brep_shape']=dict(outer_ring=dict(vertices=[dict(x=x,y=y) for x,y in list(h.exterior.coords)[:-1]]),inner_rings=[dict(vertices=[dict(x=x,y=y) for x,y in list(ring.coords)[:-1]]) for ring in h.interiors]);out.append(z)
   continue
 out.append(q)
r=out
base=a.base_native.read_bytes();orig=json.loads(base);protected=[q for q in orig if q['type'] in ['pcb_board','pcb_hole'] or q['type'] in ['pcb_trace','pcb_via'] and q.get('net_name','').startswith('DDR_') or q['type'] in ['pcb_smtpad','pcb_port'] and q.get('pcb_component_id') in ['pcb_component_0','pcb_component_1','pcb_component_2','pcb_component_3']];lookup={(q['type'],q.get(q['type']+'_id')):q for q in r};assert all(lookup.get((q['type'],q.get(q['type']+'_id')))==q for q in protected)
pads=json.loads(a.pads.read_bytes());fsp={q['source_port_id']:q for q in f if q['type']=='source_port'};fpp={q['pcb_port_id']:q['source_port_id'] for q in f if q['type']=='pcb_port'};fsc={q['source_component_id']:q['name'] for q in f if q['type']=='source_component'};fpc={q['pcb_component_id']:fsc[q['source_component_id']] for q in f if q['type']=='pcb_component'};fnets={q['subcircuit_connectivity_map_key']:q['name'] for q in f if q['type']=='source_net'}
for q in f:
 if q['type']=='pcb_smtpad':
  po=fsp[fpp[q['pcb_port_id']]];pads.append(dict(pcbSmtpadId=q['pcb_smtpad_id'],ref=fpc[q['pcb_component_id']],pin=str(po['pin_number']),net=fnets.get(po.get('subcircuit_connectivity_map_key'),'NC:'+fpc[q['pcb_component_id']]+'.'+po['name']),layer=q['layer'],x=q['x'],y=q['y'],width=q['width'],height=q['height'],shape=q['shape']))
a.output.mkdir(parents=True,exist_ok=False);b=json.dumps(r,separators=(',',':')).encode();(a.output/'native-floorplan.circuit.json.gz').write_bytes(gzip.compress(b,mtime=0));(a.output/'placed-pads.json').write_text(json.dumps(pads,indent=2)+'\n');netkeys={q['subcircuit_connectivity_map_key']:q['name'] for q in r if q['type']=='source_net' and q.get('subcircuit_connectivity_map_key')};intent=dict(profile='VGA_AUX300_3V3_INCOMPLETE',nativeSha256=sha(b),fragmentSha256=sha(fb),sourceBindingSha256=sha((a.fragment.parent/'source-binding.json').read_bytes()),components=[dict(ref=q['name'],sourceComponent=q,pins={str(v['pin_number']):dict(name=v['name'],net=netkeys.get(v.get('subcircuit_connectivity_map_key')),sourcePortId=v['source_port_id']) for v in r if v['type']=='source_port' and v['source_component_id']==q['source_component_id']}) for q in r if q['type']=='source_component'],manufacturingHold=True);(a.output/'electrical-intent.json').write_text(json.dumps(intent,indent=2)+'\n');here=Path(__file__).resolve().parent;spec=importlib.util.spec_from_file_location('delta',here.parent/'compact-circuit-delta.py');d=importlib.util.module_from_spec(spec);spec.loader.exec_module(d);patch=d.create(base,b);assert d.restore(base,patch)==b;(a.output/'candidate.delta.json.gz').write_bytes(gzip.compress(d.encode(patch),mtime=0));receipt=dict(profile='VGA_AUX300_3V3_INCOMPLETE',inputSha256=sha(raw),fragmentSha256=sha(fb),candidateSha256=sha(b),retiredParts=sorted(retired_names),removedBuckRecords=removed,connectorCopperCuts=cut_records,connectorPortBindings=rebound,protectedRecordsUnchanged=len(protected),physicalNewPads=len(pads),sourceBindingSha256=sha((a.fragment.parent/'source-binding.json').read_bytes()),newFragmentUnrouted=True,connectivityPassed=False,fullDrcPassed=False,powerDCPassed=False,manufacturingHold=True);(a.output/'aux-integration-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps({k:v for k,v in receipt.items() if k not in ['removedBuckRecords','connectorCopperCuts']},indent=2))
