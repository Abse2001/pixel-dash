#!/usr/bin/env python3
"""Portable fresh coupon/schema/actual-converter/independent-CAM replay with locked implementations."""
import argparse,hashlib,json,subprocess,sys,importlib.metadata
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('node_modules',type=Path);p.add_argument('fresh_work',type=Path);a=p.parse_args();assert not a.fresh_work.exists();a.fresh_work.mkdir(parents=True);here=Path(__file__).parent;sha=lambda b:hashlib.sha256(b).hexdigest();pins={'circuit-json-to-gerber/dist/index.js':'dabd0fa247ad9ec90313c8d27994b4c7074022c237d3812c86aef1d4d092b3c2','circuit-json-to-gerber/dist/chunk-GC3SJLDJ.js':'87ece7907a3ae96b0383b98e8e1296662c37a3c1e576274f93ddfd112496f46b','circuit-json/dist/index.mjs':'546bb1db00b059ad9245990414e6403c47a0f9d9f9aa88ec30e5dc0094a48716','tscircuit/node_modules/circuit-json/dist/index.mjs':'4319678c899a0165ebdf9b374310426c7c13b590f3977c68a5b76e125522b1b1'}
def verify():
 for f,h in pins.items():assert sha((a.node_modules/f).read_bytes())==h,'Unreviewed actual JS implementation: '+f
verify();steps=[]
def run(label,args,save=None):
 z=subprocess.run([str(v)for v in args],capture_output=True,text=True);assert z.returncode==0,(label,z.stdout,z.stderr);steps.append(dict(step=label,exitCode=0,stdoutSha256=sha(z.stdout.encode()),stderrSha256=sha(z.stderr.encode())))
 if save:(a.fresh_work/save).write_text(z.stdout)
run('build-reference',[sys.executable,here/'build-coupon.py',a.fresh_work]);coupon=a.fresh_work/'coupon.circuit.json';assert sha(coupon.read_bytes())=='2bb9308a951bde7332ece0fa248e6805fd828ed423d12cc09172549a43bf3818'
run('independent-primary-audit',[sys.executable,here/'audit-coupon.py',coupon,a.fresh_work/'native-coupon-review.json'])
run('both-real-schemas',[a.node_modules/'.bin/bun',here/'validate-coupon.mjs',coupon,a.node_modules/'circuit-json/dist/index.mjs',a.node_modules/'tscircuit/node_modules/circuit-json/dist/index.mjs'],'schema-retention.json')
run('actual-converter',[a.node_modules/'.bin/bun',here/'export-coupon.mjs',coupon,a.fresh_work/'cam',a.node_modules/'circuit-json-to-gerber/dist/index.js'],'actual-converter-files.json')
run('independent-plotted-CAM',[sys.executable,here/'check-cam.py',a.fresh_work/'cam',a.fresh_work/'cam-review.json'])
run('five-actual-CAM-negative-controls',[sys.executable,here/'test-cam-controls.py',coupon,a.node_modules,a.fresh_work/'controls',a.fresh_work/'cam-negative-controls.json'])
verify();toolnames=['build-coupon.py','audit-coupon.py','validate-coupon.mjs','export-coupon.mjs','check-cam.py','gerber_geometry.py','test-cam-controls.py','run-review.py'];out=dict(couponSha256=sha(coupon.read_bytes()),javascriptImplementationSha256=pins,reviewToolSha256={f:sha((here/f).read_bytes())for f in toolnames},packageVersions={name:importlib.metadata.version(name)for name in ['gerbonara','shapely']},steps=steps,allCouponChecksAndNegativeControlsPassed=True,fullBoardCamPassed=False,manufacturingApproval=False);(a.fresh_work/'replay-receipt.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(dict(steps=len(steps),allCouponChecksAndNegativeControlsPassed=True)))
