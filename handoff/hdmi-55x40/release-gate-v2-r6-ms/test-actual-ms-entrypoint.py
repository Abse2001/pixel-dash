#!/usr/bin/env python3
"""Actual current export.ts controls on original-MS sources, before expensive DFM."""
import argparse,copy,gzip,hashlib,json,os,shutil,subprocess,sys,time
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('repository',type=Path);p.add_argument('native',type=Path);p.add_argument('node_modules',type=Path);p.add_argument('work',type=Path);p.add_argument('receipt',type=Path);a=p.parse_args();assert not a.work.exists();m=a.repository/'source/pipeline/module';sha=lambda b:hashlib.sha256(b).hexdigest();raw=a.native.read_bytes();assert sha(raw)=='957df71c175f9c67d2dd97b512df4e80b8bfc953c6a9f40359ce383131d4fbd8';rows=json.loads(raw)
files=[q for q in m.rglob('*')if q.is_file()and not any(z in ['dist','fab','node_modules','__pycache__']for z in q.relative_to(m).parts)];assert shutil.disk_usage(a.work.parent).free>2**31+sum(q.stat().st_size for q in files)+10**6,'2GiB post-stage guard';stage=a.work/'source/pipeline/module';stage.mkdir(parents=True)
for q in files:
 dest=stage/q.relative_to(m);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(q,dest)
(stage/'node_modules').symlink_to(a.node_modules.resolve(),target_is_directory=True);(a.work/'handoff').symlink_to((a.repository/'handoff').resolve(),target_is_directory=True)
plan=gzip.decompress((a.repository/'handoff/hdmi-55x40/exact-recovery/checks/source-bound-plan.json.gz').read_bytes());(stage/'plan.json').write_bytes(plan)
js_paths=['circuit-json-to-gerber/dist/index.js','circuit-json-to-gerber/dist/chunk-GC3SJLDJ.js','circuit-json/dist/index.mjs','tscircuit/node_modules/circuit-json/dist/index.mjs'];js_pins={p:sha((a.node_modules/p).read_bytes())for p in js_paths};assert set(js_pins.values())=={'dabd0fa247ad9ec90313c8d27994b4c7074022c237d3812c86aef1d4d092b3c2','87ece7907a3ae96b0383b98e8e1296662c37a3c1e576274f93ddfd112496f46b','546bb1db00b059ad9245990414e6403c47a0f9d9f9aa88ec30e5dc0094a48716','4319678c899a0165ebdf9b374310426c7c13b590f3977c68a5b76e125522b1b1'};pins={str(q.relative_to(m)):sha(q.read_bytes())for q in files if q.suffix in ['.py','.ts','.tsx','.mjs']or q.name in ['native-body-catalog.json','native-package-envelope-contracts.json','native-review-registry.json']};results=[]
def unit(ref):
 s=next(q for q in rows if q['type']=='source_component'and q.get('name')==ref);sid=s['source_component_id'];c=next(q for q in rows if q['type']=='pcb_component'and q.get('source_component_id')==sid);cid=c['pcb_component_id'];return copy.deepcopy([q for q in rows if q['type']=='pcb_board'or q.get('source_component_id')==sid or q.get('pcb_component_id')==cid])
def run(name,data,predicate,native_path=None,extra=None):
 work=a.work/name;work.mkdir();native=native_path or work/'unit.json'
 if native_path is None:native.write_text(json.dumps(data,separators=(',',':')))
 out=work/'output';manifest={'native':str(native.resolve()),'nativeSha256':sha(native.read_bytes()),'plan':str((stage/'plan.json').resolve()),'planSha256':sha(plan),'voltage':'3.3','output':str(out.resolve())};manifest.update(extra or {});mp=work/'manifest.json';mp.write_text(json.dumps(manifest,indent=2)+'\n');env=dict(os.environ,NATIVE_EXPORT_MANIFEST=str(mp.resolve()),PCB_PYTHON=sys.executable,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1');start=time.monotonic();z=subprocess.run([str(a.node_modules/'.bin/bun'),str(stage/'export.ts')],capture_output=True,text=True,env=env,timeout=90);log=z.stdout+z.stderr;(work/'entrypoint.log').write_text(log);assert z.returncode!=0 and'Native export: actual DFM'not in log and not list(out.rglob('*.zip')),(name,log[-3000:]);reports={}
 for q in ['native-source-completeness.json','native-all-bodies.json']:
  if(out/q).exists():reports[q]=json.loads((out/q).read_bytes())
 assert predicate(reports,log),(name,log[-4000:]);results.append({'case':name,'exitCode':z.returncode,'nativeSha256':manifest['nativeSha256'],'elapsedSeconds':time.monotonic()-start,'firstFailedGate':next((q for q,r in reports.items()if not r['passed']),None),'rejectionVerified':True,'artworkGenerated':False,'dfmOrSolverInvoked':False,'logSha256':sha(log.encode())})
 if native_path is None:native.unlink()
 return reports
body=lambda r:r['native-all-bodies.json'];source=lambda r:r['native-source-completeness.json']
actual=run('actual-original957',None,lambda r,l:source(r)['passed']and body(r)['knownBodyCount']==263 and len(body(r)['unknownBodies'])==2 and len(body(r)['findings'])==12 and not body(r)['axisFailures']and not body(r)['sourceIdentityFailures']and len(body(r)['conditionalPackageEnvelopeContracts'])==1,native_path=a.native)
for ref in ['C_LS_CT','R_CM4_3V3_FB1','R_CM4_3V3_FB2']:
 r=unit(ref);s=next(q for q in r if q['type']=='source_component');s['capacitance'if ref=='C_LS_CT'else'resistance']*=2;run(ref+'-wrong-nominal',r,lambda r,l:source(r)['passed']and bool(body(r)['sourceIdentityFailures']))
r=unit('U_CARRIER_I2C');next(q for q in r if q['type']=='pcb_component')['rotation']+=90;run('tca-wrong-axis',r,lambda r,l:source(r)['passed']and bool(body(r)['axisFailures']))
for ref in ['Q_CARRIER_DISCHARGE','U_EXTRST']:
 r=unit(ref);next(q for q in r if q['type']=='pcb_component')['width']=1e-8;run(ref+'-TP-no-tinybox-alias',r,lambda r,l:source(r)['passed']and len(body(r)['unknownBodies'])==1)
r=unit('R_CM4_3V3_FB2');r=[q for q in r if q['type']not in ['pcb_component','pcb_port','pcb_smtpad']];run('unplaced-source',r,lambda r,l:not source(r)['passed']and bool(source(r)['unplacedOrMultiplyPlaced']))
run('protected-land-exemption',unit('C_LS_CT'),lambda r,l:not source(r)['passed'],extra={'reviewedLandChanges':['J1']})
original=(stage/'native-package-envelope-contracts.json').read_bytes();d=json.loads(original);next(iter(d['contracts'].values()))['incomingInspectionRequired']=False;(stage/'native-package-envelope-contracts.json').write_text(json.dumps(d))
try:run('tampered-inspection-contract',unit('U_CARRIER_I2C'),lambda r,l:not source(r)['passed']and'contract digest mismatch'in l)
finally:(stage/'native-package-envelope-contracts.json').write_bytes(original)
for name,h in pins.items():assert sha((stage/name).read_bytes())==h,'Unexpected staged producer mutation '+name
for name,h in js_pins.items():assert sha((a.node_modules/name).read_bytes())==h
assert sha(a.native.read_bytes())=='957df71c175f9c67d2dd97b512df4e80b8bfc953c6a9f40359ce383131d4fbd8'
a.receipt.write_text(json.dumps({'originalNativeSha256':sha(raw),'planSha256':sha(plan),'sourceToolsetSha256':pins,'actualJsImplementationSha256':js_pins,'cases':results,'allRejectionsVerified':True,'originalSourceAndNativeUnchanged':True,'scope':'Actual production export.ts source/body admissions only; no expensive downstream DFM/CAM/native electrical simulation or manufacturing approval'},indent=2)+'\n');print(len(results),'real original-MS entrypoint rejections verified')
