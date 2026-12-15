"""Run the actual private local tscircuit CLI on the held original-MS native.

Only135 inherited courtyard diagnostic records are omitted from the CLI input;
allphysical/source records remain. This is a prebuilt-JSON build, not a router
or complete native/CAM approval. No upload or publication command is used.
"""
import argparse,gzip,hashlib,json,os,shutil,subprocess,time
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('native',type=Path);p.add_argument('node_modules',type=Path);p.add_argument('work',type=Path);p.add_argument('receipt',type=Path);p.add_argument('--resume-staged',action='store_true');a=p.parse_args();H=lambda b:hashlib.sha256(b).hexdigest();raw=a.native.read_bytes();assert H(raw)=='0358325dfe7f9a7a8fe83c2debec515e78fcc67b116538006375706b11b8f64a';rows=json.loads(raw);errors=[q for q in rows if 'error'in q['type']];assert len(errors)==135 and all(q['type']=='pcb_courtyard_overlap_error'for q in errors);kept=[q for q in rows if q['type']!='pcb_courtyard_overlap_error'];staged=json.dumps(kept,separators=(',',':')).encode()
if a.work.exists():assert a.resume_staged and (a.work/'index.circuit.json').read_bytes()==staged and not(a.work/'dist').exists(),'Only verified pre-build staging can resume'
else:a.work.mkdir(parents=True)
assert shutil.disk_usage(a.work.parent).free>2**31+3*len(staged),'2GiB reserve after local build budget';(a.work/'index.circuit.json').write_bytes(staged);(a.work/'package.json').write_text(json.dumps(dict(name='hdmi55x40-ms7210-held-local-replay',version='0.0.0',private=True))+'\n');(a.work/'tscircuit.config.json').write_text(json.dumps(dict(mainEntrypoint='index.circuit.json',alwaysUseLatestTscircuitOnCloud=False))+'\n')
if not(a.work/'node_modules').exists():(a.work/'node_modules').symlink_to(a.node_modules.resolve(),target_is_directory=True)
bun=a.node_modules/'.bin/bun';cli=a.node_modules/'tscircuit/cli.mjs';env=dict(os.environ,PATH=str(a.node_modules/'.bin')+os.pathsep+os.environ['PATH'],XDG_CONFIG_HOME=str(a.work/'.config'));version=subprocess.run([str(bun),str(cli),'--version'],capture_output=True,text=True,env=env,timeout=30);assert version.returncode==0,version.stdout+version.stderr
log=a.work/'actual-build.log';start=time.monotonic();stop=None
with log.open('wb')as out:
 z=subprocess.Popen([str(bun),str(cli),'build','index.circuit.json'],cwd=a.work,env=env,stdout=out,stderr=subprocess.STDOUT)
 while z.poll()is None:
  if shutil.disk_usage(a.work).free<2**31 or time.monotonic()-start>180:
   stop='disk-reserve'if shutil.disk_usage(a.work).free<2**31 else'wall-budget';z.terminate();z.wait(timeout=10);break
  time.sleep(1)
code=z.returncode;built=a.work/'dist/index/circuit.json';report=dict(scope=__doc__,nativeSha256=H(raw),stagedSha256=H(staged),stagedRecords=len(kept),omittedInheritedCourtyardDiagnostics=len(errors),actualCommand=['bun','tscircuit/cli.mjs','build','index.circuit.json'],cliVersionOutput=version.stdout.strip(),cliImplementationSha256=H(cli.read_bytes()),exitCode=code,guardStop=stop,elapsedSeconds=time.monotonic()-start,buildLogSha256=H(log.read_bytes()),manufacturingApproval=False)
if built.exists():
 b=built.read_bytes();parsed=json.loads(b);report.update(outputSha256=H(b),outputRecords=len(parsed),recordEquality=parsed==kept)
 if code==0:assert parsed==kept,'Actual CLI changed source/physical records'
a.receipt.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report));assert code==0 and report.get('recordEquality')
