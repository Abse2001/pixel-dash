#!/usr/bin/env python3
"""Fresh actual-native83-ball coupon replays; no whole-board release or native write."""
import argparse,json,gzip,hashlib,subprocess,sys,importlib.metadata
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('repository',type=Path);p.add_argument('v49',type=Path);p.add_argument('v46',type=Path);p.add_argument('node_modules',type=Path);p.add_argument('fresh_work',type=Path);a=p.parse_args();assert not a.fresh_work.exists();a.fresh_work.mkdir(parents=True);here=Path(__file__).parent;sha=lambda b:hashlib.sha256(b).hexdigest();pins={'circuit-json-to-gerber/dist/index.js':'dabd0fa247ad9ec90313c8d27994b4c7074022c237d3812c86aef1d4d092b3c2','circuit-json-to-gerber/dist/chunk-GC3SJLDJ.js':'87ece7907a3ae96b0383b98e8e1296662c37a3c1e576274f93ddfd112496f46b','circuit-json/dist/index.mjs':'546bb1db00b059ad9245990414e6403c47a0f9d9f9aa88ec30e5dc0094a48716','tscircuit/node_modules/circuit-json/dist/index.mjs':'4319678c899a0165ebdf9b374310426c7c13b590f3977c68a5b76e125522b1b1'}
def verify():
 for f,h in pins.items():assert sha((a.node_modules/f).read_bytes())==h,'Actual JS implementation changed: '+f
verify();steps=[]
def run(label,args,save=None):
 z=subprocess.run([str(x)for x in args],capture_output=True,text=True);assert z.returncode==0,(label,z.stdout,z.stderr);steps.append(dict(step=label,exitCode=0,stdoutSha256=sha(z.stdout.encode()),stderrSha256=sha(z.stderr.encode())))
 if save:(a.fresh_work/save).write_text(z.stdout)
run('native-hash-and-prior334-record-binding',[sys.executable,here/'extract-bind.py',a.repository,a.v49,a.v46,a.fresh_work])
for v in ['v49','v46']:
 f=a.fresh_work/(v+'.json');f.write_bytes(gzip.decompress((a.fresh_work/(v+'-avc.circuit.json.gz')).read_bytes()))
 run(v+'-independent-primary-grid',[sys.executable,here/'audit-subset.py',v,f,a.fresh_work/(v+'-native-review.json')])
 run(v+'-both-real-schemas',[a.node_modules/'.bin/bun',here/'validate-coupon.mjs',f,a.node_modules/'circuit-json/dist/index.mjs',a.node_modules/'tscircuit/node_modules/circuit-json/dist/index.mjs'],v+'-schema.json')
 run(v+'-actual-converter',[a.node_modules/'.bin/bun',here/'export-coupon.mjs',f,a.fresh_work/(v+'-cam'),a.node_modules/'circuit-json-to-gerber/dist/index.js'],v+'-actual-converter.json')
 run(v+'-independent-plotted-CAM',[sys.executable,here/'check-cam.py',v,a.fresh_work/(v+'-cam'),a.fresh_work/(v+'-cam-review.json')])
run('six-actual-CAM-and-two-semantic-negative-controls',[sys.executable,here/'test-controls.py',a.fresh_work/'v49.json',a.node_modules,a.fresh_work/'negative-work',a.fresh_work/'negative-controls.json']);verify();tools=['extract-bind.py','audit-subset.py','export-coupon.mjs','validate-coupon.mjs','check-cam.py','gerber_geometry.py','test-controls.py','run-review.py'];report=dict(javascriptImplementationSha256=pins,reviewToolsSha256={f:sha((here/f).read_bytes())for f in tools},packageVersions={n:importlib.metadata.version(n)for n in ['gerbonara','shapely']},steps=steps,current334RecordsEqualPriorCorrectedCoupon=True,sourcePortRows83EqualBetweenOrientations=True,bothSourceSchemasPreserveAll334Records=True,actualMaskOverride05Verified=True,omittedMarginDoesNotDefaultTo025=True,currentPasteAlreadyCorrect=True,noNativeOrProductionToolWrites=True,fullBoardCamPassed=False,manufacturingApproval=False);(a.fresh_work/'replay-receipt.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(dict(steps=len(steps),allActualCouponChecksAndCounterexamplesPassed=True)))
