import json,hashlib,collections
from pathlib import Path
import argparse
parser=argparse.ArgumentParser();parser.add_argument('--work-root',type=Path,required=True);root=parser.parse_args().work_root;module=root/'project/source/pipeline/module';native=root/'restored/layout-zero-clearance.circuit.json';cj=json.loads(native.read_bytes());plan=json.loads((module/'plan.json').read_bytes())
sc={r['source_component_id']:r['name'] for r in cj if r['type']=='source_component'};sp={r['source_port_id']:r for r in cj if r['type']=='source_port'}
st={r['source_trace_id']:r for r in cj if r['type']=='source_trace'};sn={r['source_net_id']:r for r in cj if r['type']=='source_net'};labels=collections.defaultdict(set)
for r in cj:
 if r['type']=='source_net' and r.get('subcircuit_connectivity_map_key'):labels[r['subcircuit_connectivity_map_key']].add(r['name'])
 if r['type']=='pcb_trace' and r.get('source_trace_id') in st:
  trace=st[r['source_trace_id']]; key=trace.get('subcircuit_connectivity_map_key')
  if key and r.get('net_name'):labels[key].add(r['net_name'])
assert all(len(v)==1 for v in labels.values()),[(k,v) for k,v in labels.items() if len(v)!=1]
assigned={}
for p in sp.values():
 key=p.get('subcircuit_connectivity_map_key');name=sc[p['source_component_id']];pins=[p.get('name','')]+p.get('port_hints',[]);pin=next((x for x in pins if x.startswith('pin') or (name in ('U1','U_DDR') and x[0:1].isalpha() and any(y.isdigit() for y in x))),p.get('name'))
 if key in labels: assigned[(name,pin)]=next(iter(labels[key]))
changes=[]
for part in plan['parts']:
 for pin,old in list(part['nets'].items()):
  new=assigned.get((part['name'],pin),old)
  if new!=old:changes.append({'ref':part['name']+'.'+pin,'old':old,'new':new});part['nets'][pin]=new
existing={p['name'] for p in plan['parts']}
for name in sorted(set(sc.values())-existing-{'U1','U_DDR','J1','J2'}):
 nets={pin:net for (ref,pin),net in assigned.items() if ref==name}
 if nets:plan['parts'].append({'name':name,'part':'native-source-map-only','nets':nets})
(module/'plan.json').write_text(json.dumps(plan,indent=1)+'\n');(root/'checks/source-map-binding.json').write_text(json.dumps({'nativeSha256':hashlib.sha256(native.read_bytes()).hexdigest(),'labelsResolved':len(labels),'assignedSourcePorts':len(assigned),'changedExistingPadLabels':changes,'addedComponentLabels':len(plan['parts'])-252,'scope':'Only input pad labels rebound from authored source connectivity keys and trace net labels. No copper edits.'},indent=2)+'\n');print('labels',len(labels),'assignments',len(assigned),'changes',changes)
