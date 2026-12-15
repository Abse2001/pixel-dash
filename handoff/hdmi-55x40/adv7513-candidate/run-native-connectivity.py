#!/usr/bin/env python3
"""Run preserved exact-copper checker with a separately source-bound pad-label plan; expected incomplete failure."""
import argparse,collections,gzip,hashlib,json,os,pathlib,shutil,subprocess,sys,time
p=argparse.ArgumentParser();p.add_argument('native',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);p.add_argument('--tool-repository',type=pathlib.Path);a=p.parse_args();here=pathlib.Path(__file__).resolve().parent;root=here.parents[2];m=(a.tool_repository or root)/'source/pipeline/module';a.output.mkdir(parents=True,exist_ok=False);raw=gzip.decompress(a.native.read_bytes());cj=json.loads(raw);sha=lambda b:hashlib.sha256(b).hexdigest();native=a.output/'candidate.circuit.json';native.write_bytes(raw)
for name in ['check-rendered-connectivity.py','check-locked-routing-feasibility.py','native_pad_geometry.py','routes.json','pours.json','ddr/frozen-layout.json','frozen-inputs/protected-secondary.json']:
 dst=a.output/name;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(m/name,dst)
plan=json.loads((m/'plan.json').read_bytes());sc={r['source_component_id']:r['name'] for r in cj if r['type']=='source_component'};labels=collections.defaultdict(set);traces={q['source_trace_id']:q for q in cj if q['type']=='source_trace'}
for r in cj:
 if r['type']=='source_net' and r.get('subcircuit_connectivity_map_key'):labels[r['subcircuit_connectivity_map_key']].add(r['name'])
 if r['type']=='pcb_trace':
  key=r.get('subcircuit_connectivity_map_key') or traces.get(r.get('source_trace_id'),{}).get('subcircuit_connectivity_map_key')
  if key:labels[key].add(r['net_name'])
assert all(len(x)==1 for x in labels.values())
parts={x['name']:dict(x) for x in plan['parts'] if x['name'] in sc.values()};assigned=0
for r in cj:
 if r['type']!='source_port':continue
 ref=sc[r['source_component_id']];key=r.get('subcircuit_connectivity_map_key')
 if key not in labels:continue
 net=next(iter(labels[key]));hints=[r['name']]+r.get('port_hints',[])
 if ref in ['U1','U_DDR']:
  plan['ballNet'][ref+'.'+r['name']]=net
 elif ref not in ['J1','J2']:
  part=parts.setdefault(ref,dict(name=ref,part='native-source-map-only',nets={}))
  for hint in hints:
   if hint:part['nets'][hint]=net
 assigned+=1
# Connector labels are authored native identities too. Rebind role/route overrides,
# rather than leaving legacy connector power labels after an explicit power split.
connector_labels={}
for r in cj:
 if r['type']=='source_port' and sc.get(r['source_component_id']) in ['J1','J2']:
  key=r.get('subcircuit_connectivity_map_key')
  if key in labels:connector_labels[(sc[r['source_component_id']],r['name'])]=next(iter(labels[key]))
for q in plan['pins']:
 if (q['conn'],q['pin']) in connector_labels:q['role']=connector_labels[(q['conn'],q['pin'])]
route_meta=json.loads((a.output/'routes.json').read_bytes());route_meta['nets']={k:v for k,v in route_meta['nets'].items() if (v.get('conn'),v.get('pin')) not in connector_labels};(a.output/'routes.json').write_text(json.dumps(route_meta)+'\n')
plan['parts']=list(parts.values());(a.output/'plan.json').write_text(json.dumps(plan,indent=1)+'\n');env=dict(os.environ,FEASIBILITY_CIRCUIT=str(native),EXACT_REPORT=str(a.output/'exact-report.json'),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1');start=time.monotonic();command=[sys.executable,str(a.output/'check-rendered-connectivity.py')]
with (a.output/'checker.log').open('xb') as log:proc=subprocess.run(command,cwd=a.output,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=300)
report=json.loads((a.output/'exact-report.json').read_bytes());summary=dict(scope='Existing exact rendered-copper entrypoint on INCOMPLETE native candidate; pad labels rebound from actual authored native keys; old routes/pours files retained only as checker compatibility metadata, not substituted geometry',candidateSha256=sha(raw),checkerSha256=sha((a.output/'check-rendered-connectivity.py').read_bytes()),extractorSha256=sha((a.output/'check-locked-routing-feasibility.py').read_bytes()),padGeometrySha256=sha((a.output/'native_pad_geometry.py').read_bytes()),boundPlanSha256=sha((a.output/'plan.json').read_bytes()),sourcePortsBound=assigned,exitCode=proc.returncode,elapsedSeconds=time.monotonic()-start,netCount=report['netCount'],disconnectedNets=report['disconnectedNets'],shortContactCount=len(report['shorts']),shortContacts=report['shorts'],geometricCopperPass=report['pass_'],sourceOnlyUnplacedPartsNotCovered=True,manufacturingHold=True);(a.output/'connectivity-summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps({k:v for k,v in summary.items() if k!='shortContacts'},indent=2));raise SystemExit(0 if proc.returncode in [0,1] else proc.returncode)
