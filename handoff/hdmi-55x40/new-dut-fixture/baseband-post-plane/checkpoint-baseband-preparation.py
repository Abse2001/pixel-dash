"""Preserve source-only input contracts and completed controls, never active outputs."""
import pathlib,json,hashlib,gzip,tarfile,io,shutil
src=pathlib.Path('/workspace/hdmi-ms-dut-fixture');casebase=pathlib.Path('/workspace/hdmi-ms-baseband-air');model=pathlib.Path('/workspace/hdmi-ms-common4f-post-plane-baseband');out=pathlib.Path('/workspace/hdmi-si/handoff/hdmi-55x40/new-dut-fixture/baseband-post-plane');out.mkdir(exist_ok=False);sha=lambda b:hashlib.sha256(b).hexdigest()
for n in ['measurement_deck.py','manufacturing_deck.py','deck_recipe.py','build-post-plane-variant.py','enrich-post-plane-receipt.py','preprocess-post-plane.py','audit-post-plane-topology.py','build-baseband-air.py','run-baseband-air.py','run-air-control-v2.py','run-air-control-v3.py','run-air-control-ftz.py','build-baseband-air-post.py','compare-air-source-operators.py']:shutil.copy2(src/n,out/n)
md=out/'whole-model';md.mkdir()
for n in ['measurement.recipe.json','receipt.json','receipt-before-inventory-correction.json','inventory-correction.json']:shutil.copy2(model/n,md/n)
for n in ['frozen-inputs.json','post40k-frozen-inputs.json']:shutil.copy2(casebase/n,out/n)
inputs=out/'air-fixed-inputs';inputs.mkdir()
for case in ['100-diff','100-common','200-diff','100-diff-post40k-t1','100-common-post40k-t1','200-diff-post40k-t1']:
 p=inputs/case;p.mkdir()
 for n in ['deck.xml','input.json']:shutil.copy2(casebase/case/n,p/n)
archives=[]
for case in ['100-diff','performance1000-t3','performance1000-t1','100-diff-post40k-t1','100-common-post40k-t1']:
 p=casebase/case;r=json.loads((p/'march-run.json').read_bytes());assert r['exit']==0 or r['guardStop'] is not None;files={f.name:sha(f.read_bytes()) for f in p.iterdir() if f.is_file()};dest=out/(case+'.tar.gz')
 with dest.open('wb') as f:
  with gzip.GzipFile(fileobj=f,mode='wb',mtime=0) as gz:
   with tarfile.open(fileobj=gz,mode='w') as tar:
    for n in sorted(files):
     b=(p/n).read_bytes();ti=tarfile.TarInfo(n);ti.size=len(b);ti.mtime=0;ti.mode=0o600;tar.addfile(ti,io.BytesIO(b))
 with tarfile.open(dest) as tar:assert {i.name:sha(tar.extractfile(i).read()) for i in tar.getmembers()}==files
 archives.append({'case':case,'archiveSha256':sha(dest.read_bytes()),'allFilesVerified':True,'normalRun':r['exit']==0 and r['guardStop'] is None,'actualThreads':r['threads'],'stepsRequested':r['stepsRequested']})
(out/'prepared-checkpoint.json').write_text(json.dumps({'archives':archives,'wholePostPlaneOperatorNotYetRun':True,'remaining200AIRActiveAtCheckpoint':True,'nextLongDUTNotAuthorized':True,'nativeUnchanged':'4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6','wholeDeckSha256':'fdc59a67158a6f2033fdad139089816cd5e5a9b7efa13d6c6bbb81d5796f86aa'},indent=2)+'\n');(out/'manifest.json').write_text(json.dumps({str(f.relative_to(out)):sha(f.read_bytes()) for f in out.rglob('*') if f.is_file()},indent=2)+'\n');print(out)
