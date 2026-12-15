#!/usr/bin/env python3
"""Run the pinned actual export entrypoint on an isolated, source-bound native trial."""
import argparse,gzip,hashlib,json,os,shutil,subprocess,sys,time
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('repository',type=Path);p.add_argument('directory',type=Path);p.add_argument('bound_checker_directory',type=Path);p.add_argument('node_modules',type=Path);p.add_argument('output',type=Path);a=p.parse_args();sha=lambda b:hashlib.sha256(b).hexdigest();raw=gzip.decompress((a.directory/'native-floorplan.circuit.json.gz').read_bytes());module=a.repository/'source/pipeline/module';locked={'export.ts':'cea4f24b7766c7f73659e2d954c23e71e343f483a26bb53110e81722cb284e11','export-native.ts':'a4bf09bf42d898a9af777db58146609d992fb46002033601f3fd9d9517f76da2','audit-native-dfm.py':'9e2e820062bd0fcef1653fb3284729d3e19e57f6e2334e081e4d1db9f300eb3e'}
for name,h in locked.items():assert sha((module/name).read_bytes())==h,'Changed production entrypoint/checker: '+name
summary=json.loads((a.bound_checker_directory/'connectivity-summary.json').read_bytes());assert summary['candidateSha256']==sha(raw);assert not a.output.exists();stage=a.output/'source/pipeline/module';stage.mkdir(parents=True)
for f in module.rglob('*'):
 rel=f.relative_to(module)
 if any(x in ['dist','fab','node_modules'] for x in rel.parts):continue
 if f.is_file():dest=stage/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(f,dest)
(stage/'node_modules').symlink_to(a.node_modules.resolve(),target_is_directory=True)
for name in ['plan.json','routes.json']:shutil.copyfile(a.bound_checker_directory/name,stage/name)
native=a.output/'candidate.circuit.json';native.write_bytes(raw);manifest=dict(native=str(native.resolve()),nativeSha256=sha(raw),plan=str((stage/'plan.json').resolve()),planSha256=sha((stage/'plan.json').read_bytes()),voltage='3.3',output=str((a.output/'export').resolve()));mp=a.output/'manifest.json';mp.write_text(json.dumps(manifest,indent=2)+'\n');start=time.monotonic();env=dict(os.environ,NATIVE_EXPORT_MANIFEST=str(mp.resolve()),PCB_PYTHON=sys.executable,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1');run=subprocess.run([str((a.node_modules/'.bin/bun').resolve()),str((stage/'export.ts').resolve())],cwd=stage,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=180);log=run.stdout.decode();(a.output/'actual-entrypoint.log.gz').write_bytes(gzip.compress(run.stdout,mtime=0));report=None
if 'error: {' in log:
 report,_=json.JSONDecoder().raw_decode(log[log.index('error: {')+7:]);assert report['nativeSha256']==sha(raw) and report['checkerSha256']==locked['audit-native-dfm.py'];(a.output/'actual-dfm-report.json').write_text(json.dumps(report,indent=2)+'\n')
receipt=dict(nativeSha256=sha(raw),planSha256=manifest['planSha256'],routesSha256=sha((stage/'routes.json').read_bytes()),entrypointHashes=locked,exitCode=run.returncode,elapsedSeconds=time.monotonic()-start,findingCount=report.get('findingCount') if report else None,actualDfmPassed=report.get('passed') if report else None,artworkArchivesGenerated=len(list((a.output/'export').glob('*.zip'))),fullBoardCamPassed=False,manufacturingHold=True);(a.output/'actual-export-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2));assert run.returncode==1 and report and not report['passed'],'Unexpected result requires review'
