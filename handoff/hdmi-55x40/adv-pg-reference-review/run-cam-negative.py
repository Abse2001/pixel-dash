#!/usr/bin/env python3
"""Actual converter roundtrip control: changed copper must fail original-source CAM comparison."""
import pathlib,json,subprocess,tempfile,sys,argparse
p=argparse.ArgumentParser();p.add_argument('converter',type=pathlib.Path);a=p.parse_args();here=pathlib.Path(__file__).parent;r=json.loads((here/'reference.circuit.json').read_bytes());next(q for q in r if q['type']=='pcb_smtpad')['width']+=.01
with tempfile.TemporaryDirectory(prefix='hdmi-pg-cam-negative-') as t:
 t=pathlib.Path(t);f=t/'mutant.json';f.write_text(json.dumps(r));z=subprocess.run(['node',str(here/'export-coupon.mjs'),str(f),str(t/'cam'),str(a.converter)],capture_output=True,text=True);assert z.returncode==0,z.stderr
 k=subprocess.run([sys.executable,str(here/'check-copper.py'),str(here/'reference.circuit.json'),str(t/'cam'),str(t/'report.json')],capture_output=True,text=True);report=json.loads((t/'report.json').read_bytes());assert k.returncode==1 and not report['passed'];out=dict(case=__doc__,exportReturncode=z.returncode,checkReturncode=k.returncode,detected=True,errors=report['errors'],manufacturingApproval=False);(here/'cam-negative.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
