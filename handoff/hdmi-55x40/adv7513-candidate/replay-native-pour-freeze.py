#!/usr/bin/env python3
"""Actual immutable packaged-pour guard on recovered control and held candidate, no reference edits."""
import gzip,hashlib,json,os,shutil,subprocess,time
from pathlib import Path
h=lambda b:hashlib.sha256(b).hexdigest();repo=Path('/workspace/hdmi-baseline');out=Path('/workspace/hdmi-native-pour-freeze-v50');assert os.statvfs('/workspace').f_bavail*os.statvfs('/workspace').f_frsize>2147483648;module=out/'source/pipeline/module';module.mkdir(parents=True,exist_ok=False);files=['board-data.json','source/pipeline/module/check-package-copper-freeze.py','source/pipeline/module/check-ddr-freeze.py','source/pipeline/module/ddr/frozen-layout.json','source/pipeline/module/frozen-inputs/baseline-model.json.gz','source/pipeline/module/frozen-inputs/protected-secondary.json','source/pipeline/checks/ddr_cam.py'];hashes={}
for name in files:
 p=repo/name;dest=out/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dest);hashes[name]=h(p.read_bytes());assert h(dest.read_bytes())==hashes[name]
(module/'dist').mkdir();plan=json.load(open('/workspace/hdmi-adv-bulk1v8-bottom-v50/connectivity-r4/plan.json'));e=plan['edge'];cx,cy=(e['x0']+e['x1'])/2,(e['y0']+e['y1'])/2;assert(cx,cy)==(-50.2,17.);reports=[]
for label,pth,expected in [('recovered957',Path('/workspace/hdmi-exact/restored/layout-zero-clearance.circuit.json'),'957df71c175f9c67d2dd97b512df4e80b8bfc953c6a9f40359ce383131d4fbd8'),('held50',Path('/workspace/hdmi-adv-bulk1v8-bottom-v50/native-floorplan.circuit.json.gz'),'0fa3a2baf4b42e91e3c89d20781a40e35b84653e8091c593e67bbf8781bd6609')]:
 raw=gzip.decompress(pth.read_bytes()) if pth.suffix=='.gz' else pth.read_bytes();assert h(raw)==expected;r=json.loads(raw);pours=[]
 for q in r:
  if q['type']!='pcb_copper_pour':continue
  z=q['brep_shape'];pours.append(dict(id=q['pcb_copper_pour_id'],layer=q['layer'],net=q['net_name'],outline=[dict(x=v['x']+cx,y=v['y']+cy) for v in z['outer_ring']['vertices']],holes=[[dict(x=v['x']+cx,y=v['y']+cy) for v in ring['vertices']] for ring in z['inner_rings']]))
 p=out/(label+'-pours.json');data=json.dumps(dict(pours=pours),separators=(',',':')).encode();p.write_bytes(data);start=time.monotonic();result=subprocess.run(['/workspace/hdmi-exact/venv/bin/python',str(module/'check-package-copper-freeze.py'),'--package',str(p)],cwd=out,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=180,env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1'));(out/(label+'-guard.log.gz')).write_bytes(gzip.compress(result.stdout,mtime=0));rr=module/'dist/package-copper-freeze.json';success=None
 if result.returncode==0:success=json.load(open(rr));shutil.copyfile(rr,out/(label+'-actual-guard.json'));assert success['packageSha256']==h(data)
 reports.append(dict(case=label,nativeSha256=expected,derivedNativePoursSha256=h(data),pourCount=len(pours),coordinateTranslation=[cx,cy],exitCode=result.returncode,elapsedSeconds=time.monotonic()-start,stdout=result.stdout.decode(errors='replace')[-7000:],actualGuardReceipt=success));print(label,result.returncode,flush=True)
receipt=dict(scope=__doc__,producerSha256=h(Path(__file__).read_bytes()),inputsSha256=hashes,cases=reports,immutableReferenceFilesChanged=False,sourceOnlyPhysicalPourComparisonNotFullDdrElectricalApproval=True,manufacturingHold=True);(out/'replay-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
