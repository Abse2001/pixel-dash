#!/usr/bin/env python3
"""Revision-bound fabrication artwork evidence; never evaluates or approves hardware operation."""
import argparse,hashlib,json,re,gzip
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__);p.add_argument('manifest',type=Path);p.add_argument('module',type=Path);a=p.parse_args();m=json.loads(a.manifest.read_bytes());out=Path(m['output']);checks=[];artifacts={}
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def need(ok,text):
 checks.append({'passed':bool(ok),'check':text})
 if not ok:raise ValueError(text)
def read(name):
 path=out/name;artifacts[name]=sha(path);return json.loads(path.read_bytes())
try:
 native=Path(m['native']);need(re.fullmatch('[0-9a-f]{64}',m['nativeSha256']) and sha(native)==m['nativeSha256'],'Explicit native digest matches actual bytes');c=json.loads(native.read_bytes());plan=Path(m['plan']);need(sha(plan)==m['planSha256'],'Explicit staged plan digest matches')
 dfm=read('native-dfm.json');need(dfm['passed'] and dfm['findingCount']==0 and dfm['nativeSha256']==m['nativeSha256'] and dfm['checkerSha256']==sha(a.module/'audit-native-dfm.py'),'Actual analytic native DFM has matching producer and revision')
 drills=read('native-drills.json');need(drills['passed'] and not drills['findings'] and drills['nativeSha256']==m['nativeSha256'] and drills['checkerSha256']==sha(a.module/'audit-native-drills.py'),'Actual via diameters, hole spacing and scoped foreign-copper drill checks match producer/revision')
 npth=read('native-npth.json');need(npth['passed'] and not npth['findings'] and npth['nativeSha256']==m['nativeSha256'] and npth['checkerSha256']==sha(a.module/'audit-npth-all-copper.py') and npth['primitiveProducerSha256']==sha(a.module/'audit-native-dfm.py') and npth['inputSha256']=={k:sha(a.module/k) for k in ('plan.json','routes.json')},'Supplemental project NPTH all-copper screen matches actual producer/inputs; not a universal supplier rule')
 conn=read('native-connectivity.json');nets={r['net_name'] for r in c if r['type'] in ('pcb_trace','pcb_via','pcb_copper_pour') and r.get('net_name') and not r['net_name'].startswith(('NC:','open:'))};need(conn['pass_'] and not conn['disconnectedNets'] and not conn['shorts'] and conn['circuitSha256']==m['nativeSha256'] and {r['net'] for r in conn['components']}==nets,'All authored copper nets connected without shorts')
 need(conn['inputsSha256']=={k:sha(a.module/(k+'.json')) for k in ('plan','routes','pours')},'Connectivity is bound to actual staged planner/source label inputs')
 lands=read('protected-lands.json');need(lands['passed'] and lands['nativeSha256']==m['nativeSha256'] and lands['baselineSha256']=='7a6b0ad2826a9003a0c292847b4cc77396616909fc3547a544e917f00fbb568b','Independent retained-land baseline identity preserved')
 baseline_raw=gzip.decompress((a.module/'../../../handoff/hdmi-55x40/layout-118.circuit.json.gz').read_bytes());need(hashlib.sha256(baseline_raw).hexdigest()==lands['baselineSha256'],'Independent baseline bytes match')
 baseline=json.loads(baseline_raw);actual_by_id={r.get(r['type']+'_id'):r for r in c};source_names={r['source_component_id']:r['name'] for r in baseline if r['type']=='source_component'};component_names={r['pcb_component_id']:source_names[r['source_component_id']] for r in baseline if r['type']=='pcb_component'};changed=set(m.get('reviewedLandChanges',[]));need(not changed.intersection({'J1','J2','U1','U_DDR'}),'Protected mechanical references cannot be exempted')
 expected=[r for r in baseline if r['type'] in ('pcb_board','pcb_hole') or (r['type']=='pcb_smtpad' and component_names.get(r['pcb_component_id']) not in changed)];need(all(actual_by_id.get(r[r['type']+'_id'])==r for r in expected),'Actual retained lands, board and bores equal independent baseline outside explicitly named changes')
 body=read('native-body.json');need(body['passed'] and not body['failures'] and body['nativeSha256']==m['nativeSha256'] and body['checkerSha256']==sha(a.module/'audit-native-body.py') and body['recipeSha256']==sha(plan) and body['legacyTableSha256']==sha(a.module/'check-courtyard-exceptions.py'),'All reported native courtyard pairs have matching actual body review')
 need(body['reportedPairs']==sum(r['type']=='pcb_courtyard_overlap_error' for r in c),'Body review covers every native diagnostic pair')
 cam=read('audit.json');need(cam['passed'] and all(x['passed'] for x in cam['checks']) and cam['archiveSha256']==sha(out/'module-gerbers.zip') and cam['circuitSha256']==m['nativeSha256'],'Independent actual CAM audit matches archive and native')
 need(cam['checkerSha256']==sha(a.module/'audit-gerbers.py') and cam['planSha256']==sha(plan) and cam['routesSha256']==sha(a.module/'routes.json') and cam.get('adapterSha256')==sha(a.module/'../../../handoff/hdmi-55x40/exact-recovery/tools/audit-cam-lr.py'),'CAM producer and all actual source-label inputs are bound')
except (OSError,KeyError,ValueError,TypeError) as exc:
 if not checks or checks[-1]['passed']:checks.append({'passed':False,'check':str(exc)})
passed=bool(checks) and all(x['passed'] for x in checks)
r={'checkerSha256':sha(Path(__file__)), 'nativeSha256':m['nativeSha256'],'fabricationArtworkChecksPassed':passed,'factoryAssemblyFileReadiness':False,'physicalElectricalQualificationPassed':False,'manufacturingApproval':False,'checks':checks,'artifactsSha256':artifacts,'remaining':['Exact source and factory sourcing acceptance','Factory component library orientation and CPL zero-angle review','Physical/receiver/thermal/electrical qualification'],'scope':'Composite actual native/CAM artwork checks; body scope is reported diagnostic pairs. Replaces missing planner-item position assumptions with independently archived retained lands; never bypasses an electrical/order gate.'};(out/'native-fabrication-check.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2));raise SystemExit(not passed)
