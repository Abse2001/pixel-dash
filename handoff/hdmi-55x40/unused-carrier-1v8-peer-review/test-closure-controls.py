#!/usr/bin/env python3
"""Actual independent closure reviewer refuses ownership expansion and incomplete rebinding/rebuild claims."""
import argparse,json,tempfile,subprocess,sys,hashlib,gzip
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('repository',type=Path);p.add_argument('native_gzip',type=Path);p.add_argument('ledger',type=Path);p.add_argument('receipt',type=Path);a=p.parse_args();ledger=json.loads(a.ledger.read_bytes());native=json.loads(gzip.decompress(a.native_gzip.read_bytes()));foreign=next(q for q in native if q['type']=='pcb_trace' and q.get('net_name')=='GND');script=Path(__file__).with_name('review-closure.py');cases=[]
with tempfile.TemporaryDirectory() as td:
 t=Path(td)
 for name in ['foreign-component-owner','global-ground-copper-claim','wrong-surviving-port-rebind','missing-source-trace-rebuild']:
  q=json.loads(json.dumps(ledger))
  if name=='foreign-component-owner':q['retireNames'].append('U1');reason="set(ledger['retireNames'])==expected"
  elif name=='global-ground-copper-claim':q['privateNetCopperRecords'].append(dict(type='pcb_trace',id=foreign['pcb_trace_id'],sha256=hashlib.sha256(json.dumps(foreign,sort_keys=True,separators=(',',':')).encode()).hexdigest(),net='GND'));reason='claims==actual'
  elif name=='wrong-surviving-port-rebind':q['portRebind']['new']['source_port_id']='source_port_1070';reason="ledger['portRebind']['new']"
  else:q['affectedSourceTraces'].pop();reason="ledger['affectedSourceTraces']"
  f=t/(name+'.json');f.write_text(json.dumps(q));out=t/(name+'-out.json');r=subprocess.run([sys.executable,str(script),str(a.repository),str(a.native_gzip),str(f),str(out)],capture_output=True,text=True);assert r.returncode and not out.exists() and reason in r.stderr;cases.append(dict(case=name,rejectedBeforeReportForExpectedGuard=True))
a.receipt.write_text(json.dumps(dict(checkerSha256=hashlib.sha256(script.read_bytes()).hexdigest(),testScriptSha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),cases=cases,sourceNativeModified=False,manufacturingApproval=False),indent=2)+'\n')
