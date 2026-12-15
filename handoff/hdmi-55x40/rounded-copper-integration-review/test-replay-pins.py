#!/usr/bin/env python3
"""Actual isolated replay refuses changed geometry helper or actual converter bundle before staging."""
import argparse,ast,hashlib,json,pathlib,shutil,subprocess,sys,tempfile
p=argparse.ArgumentParser();p.add_argument('repository',type=pathlib.Path);p.add_argument('candidate_directory',type=pathlib.Path);p.add_argument('bound_checker_directory',type=pathlib.Path);p.add_argument('node_modules',type=pathlib.Path);p.add_argument('receipt',type=pathlib.Path);a=p.parse_args();helper=a.repository/'handoff/hdmi-55x40/adv7513-candidate/run-actual-native-export.py';tree=ast.parse(helper.read_text());assignments={}
for q in ast.walk(tree):
 if isinstance(q,ast.Assign):
  for target in q.targets:
   if isinstance(target,ast.Name) and target.id in ['locked','js_locked']:assignments[target.id]=ast.literal_eval(q.value)
assert len(assignments['locked'])==15 and len(assignments['js_locked'])==4;cases=[]
with tempfile.TemporaryDirectory() as td:
 root=pathlib.Path(td);repo=root/'repo';m=repo/'source/pipeline/module';m.mkdir(parents=True)
 for f in assignments['locked']:shutil.copyfile(a.repository/'source/pipeline/module'/f,m/f)
 for case in ['changed-native-geometry-helper','changed-converter-bundle-chunk']:
  out=root/case;node=a.node_modules;target=m/'native_pad_geometry.py';original=target.read_bytes()
  if case=='changed-native-geometry-helper':target.write_bytes(original+b'\n# rejected changed helper\n')
  else:
   node=root/'js'
   for f in assignments['js_locked']:
    t=node/f;t.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(a.node_modules/f,t)
   target=node/'circuit-json-to-gerber/dist/chunk-GC3SJLDJ.js';target.write_bytes(target.read_bytes()+b'\n// rejected changed bundle\n')
  r=subprocess.run([sys.executable,str(helper),str(repo),str(a.candidate_directory),str(a.bound_checker_directory),str(node),str(out)],capture_output=True,text=True);assert r.returncode!=0 and not out.exists()
  expected='Changed production entrypoint/checker: native_pad_geometry.py' if case=='changed-native-geometry-helper' else 'Changed JavaScript implementation: circuit-json-to-gerber/dist/chunk-GC3SJLDJ.js';assert expected in r.stderr;cases.append(dict(case=case,rejectedBeforeStaging=True,actualReplayExitCode=r.returncode));(m/'native_pad_geometry.py').write_bytes(original)
a.receipt.write_text(json.dumps(dict(replayHelperSha256=hashlib.sha256(helper.read_bytes()).hexdigest(),pinnedSourceFiles=15,pinnedJsFiles=4,cases=cases,manufacturingApproval=False),indent=2)+'\n')
