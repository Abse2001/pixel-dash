#!/usr/bin/env python3
"""Merge digest-bound reviewed power fragment into separate ADV native/electrical candidate."""
import argparse,copy,gzip,hashlib,importlib.util,json,pathlib
p=argparse.ArgumentParser();p.add_argument('native',type=pathlib.Path);p.add_argument('fragment',type=pathlib.Path);p.add_argument('placed_pads',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);p.add_argument('--base-native',type=pathlib.Path,default=pathlib.Path('/workspace/hdmi-exact/restored/layout-zero-clearance.circuit.json'));a=p.parse_args();here=pathlib.Path(__file__).resolve().parent;sha=lambda b:hashlib.sha256(b).hexdigest();raw=gzip.decompress(a.native.read_bytes());r=json.loads(raw);fraw=a.fragment.read_bytes();assert sha(fraw)=='4b2b3d50fef10226c8ddb1788f05fc6bb258d852c31206faafa8942a79641751';f=json.loads(fraw);design=json.loads((here/'adv7513-isolated-vga.json').read_bytes());remove={'U_ADV_1V8','C_ADV_IN','C_ADV_OUT'};sc={q['source_component_id']:q['name'] for q in r if q['type']=='source_component'};retire={sid for sid,name in sc.items() if name in remove};ports={q['source_port_id'] for q in r if q['type']=='source_port' and q['source_component_id'] in retire};r=[q for q in r if q.get('source_component_id') not in retire]
for q in r:
 if q['type']=='source_trace':q['connected_source_port_ids']=[v for v in q.get('connected_source_port_ids',[]) if v not in ports]
existing={q['name']:q for q in r if q['type']=='source_net'};ids={};keys={}
for q in f:
 if q['type']=='source_net' and q['name'] in existing:
  ids[q['source_net_id']]=existing[q['name']]['source_net_id'];keys[q['subcircuit_connectivity_map_key']]=existing[q['name']]['subcircuit_connectivity_map_key']
for q in f:
 if q['type']=='source_net' and q['source_net_id'] in ids:continue
 q=copy.deepcopy(q)
 if q['type']=='source_net':q.setdefault('member_source_group_ids',[])
 for k,v in q.items():
  if k=='subcircuit_connectivity_map_key':q[k]=keys.get(v,v)
  elif k=='source_net_id':q[k]=ids.get(v,v)
  elif k=='connected_source_net_ids':q[k]=[ids.get(x,x) for x in v]
 r.append(q)
# Publish matching editable schematic component/pin intent from actual source mapping.
fnets={q['subcircuit_connectivity_map_key']:q['name'] for q in f if q['type']=='source_net'};components=[]
for q in f:
 if q['type']=='source_component':
  pins={str(t['pin_number']):fnets.get(t.get('subcircuit_connectivity_map_key'),'NC_POWER_'+str(t['pin_number'])) for t in f if t['type']=='source_port' and t['source_component_id']==q['source_component_id']};components.append(dict(ref=q['name'],value=q.get('manufacturer_part_number',q.get('ftype')),pins=pins))
design['components']=[q for q in design['components'] if q['ref'] not in remove]+components;design['powerInput']='CM4_3V3';design['powerFragmentSha256']=sha(fraw);assert len(design['components'])==63
newnames={q['ref'] for q in design['components']};native_newnames={q['name'] for q in r if q['type']=='source_component' and '_adv_' in q['source_component_id']};assert newnames==native_newnames,(newnames-native_newnames,native_newnames-newnames)
old=json.loads(a.base_native.read_bytes());protected=[q for q in old if q['type'] in ['pcb_board','pcb_hole'] or(q['type'] in ['pcb_trace','pcb_via'] and q.get('net_name','').startswith('DDR_'))];lookup={(q['type'],q.get(q['type']+'_id')):q for q in r};assert all(lookup.get((q['type'],q.get(q['type']+'_id')))==q for q in protected)
pads=json.loads(a.placed_pads.read_bytes());fsc={q['source_component_id']:q['name'] for q in f if q['type']=='source_component'};fpc={q['pcb_component_id']:fsc[q['source_component_id']] for q in f if q['type']=='pcb_component'};fpp={q['pcb_port_id']:q['source_port_id'] for q in f if q['type']=='pcb_port'};fsp={q['source_port_id']:q for q in f if q['type']=='source_port'}
for q in f:
 if q['type']=='pcb_smtpad':
  port=fsp[fpp[q['pcb_port_id']]];pads.append(dict(ref=fpc[q['pcb_component_id']],pin=str(port['pin_number']),net=fnets.get(port.get('subcircuit_connectivity_map_key'),'NC_POWER_'+str(port['pin_number'])),layer=q['layer'],x=q['x'],y=q['y'],width=q['width'],height=q['height'],shape=q['shape']))
a.output.mkdir(parents=True,exist_ok=False);b=json.dumps(r,separators=(',',':')).encode();(a.output/'native-floorplan.circuit.json.gz').write_bytes(gzip.compress(b,mtime=0));(a.output/'placed-pads.json').write_text(json.dumps(pads,indent=2)+'\n');(a.output/'electrical-intent.json').write_text(json.dumps(design,indent=2)+'\n');spec=importlib.util.spec_from_file_location('delta',here.parent/'compact-circuit-delta.py');d=importlib.util.module_from_spec(spec);spec.loader.exec_module(d);base=a.base_native.read_bytes();patch=d.create(base,b);assert d.restore(base,patch)==b;(a.output/'native-power.delta.json.gz').write_bytes(gzip.compress(d.encode(patch),mtime=0));report=dict(inputNativeSha256=sha(raw),powerFragmentSha256=sha(fraw),candidateSha256=sha(b),electricalNewComponents=63,placedNewComponents=7,unplacedNewComponents=56,powerClusterCenterMm=[23,0],physicalNewPads=len(pads),protectedDdrMechanicalRecordsUnchanged=len(protected),sourceNetNamesMergedByAuthoredIdentity=True,sourceSchemaNormalization=['new source_net member_source_group_ids defaults to empty'],powerFullBoardDCPassed=False,globalConnectivityPassed=False,fullDrcPassed=False,manufacturingHold=True);(a.output/'power-merge-receipt.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
