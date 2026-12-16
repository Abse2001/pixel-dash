import pathlib,json,gzip,tarfile,io,hashlib,shutil
base=pathlib.Path('/workspace/hdmi-ms-baseband-air');tools=pathlib.Path('/workspace/hdmi-ms-dut-fixture');out=pathlib.Path('/workspace/hdmi-si/handoff/hdmi-55x40/new-dut-fixture/baseband-post-plane');sha=lambda b:hashlib.sha256(b).hexdigest();archives=[]
for case in ['200-diff-post40k-t1','100-diff-post40k-t1-ftz']:
 p=base/case;r=json.loads((p/'march-run.json').read_bytes());assert r['exit']==0 and r['guardStop'] is None;files={f.name:sha(f.read_bytes()) for f in p.iterdir() if f.is_file()};dest=out/(case+'.tar.gz')
 with dest.open('wb') as f:
  with gzip.GzipFile(fileobj=f,mode='wb',mtime=0) as gz:
   with tarfile.open(fileobj=gz,mode='w') as tar:
    for n in sorted(files):
     b=(p/n).read_bytes();ti=tarfile.TarInfo(n);ti.size=len(b);ti.mtime=0;ti.mode=0o600;tar.addfile(ti,io.BytesIO(b))
 with tarfile.open(dest) as t:assert {i.name:sha(t.extractfile(i).read()) for i in t.getmembers()}==files
 archives.append({'case':case,'sha256':sha(dest.read_bytes()),'allFilesVerified':True,'normal40k':True})
for n in ['baseband-air-reduction.json','ftz-paired-comparison.json','reduction.stdout']:shutil.copy2(base/n,out/n)
for n in ['reduce-baseband-air.py','compare-ftz-air-fields.py','checkpoint-completed-air.py','preprocess-post-plane-detached.py','detach-demo-child.py','detach-demo.json','detach-demo.stdout']:shutil.copy2(tools/n,out/n)
(out/'completed-air-checkpoint.json').write_text(json.dumps({'archives':archives,'all3DefaultFP40kControlsNormal':True,'nativeOperatorAll5Vector3CoordinateArraysExact':True,'FTZPolicy':'NOT_ADOPTED bycoordinator:4.86%singletrialgain notclearbenefit; measuredprobeperturbationsretained, noerrorwaiver','maximumMeasuredFTZProbePeakNormalizedDifference':6.050699370821775e-7,'maximumFresh200GammaErrorUsingFixedOldAIRCalibration':1.5018716277324116e-5,'AIRCalibrationNotTransferredToDUT':True,'wholePostPlaneNoMarchActive':True,'longDUTNotLaunched':True,'selectedNativeFPRuntime':'Original defaultFP +pinnedAABBonly','originalParentExitDemonstrationOnly':True,'VMRestartNotProtected':True},indent=2)+'\n');(out/'manifest.json').write_text(json.dumps({str(f.relative_to(out)):sha(f.read_bytes()) for f in out.rglob('*') if f.is_file() and f.name!='manifest.json'},indent=2)+'\n')
