#!/usr/bin/env python3
import argparse,gzip,hashlib,json,subprocess,sys,tempfile
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('native_gzip',type=Path);p.add_argument('receipt',type=Path);a=p.parse_args();base=Path(__file__).parent;raw=gzip.decompress(a.native_gzip.read_bytes());assert hashlib.sha256(raw).hexdigest()=='0a5db20fdaf9821f4acc230e22bb55caf72caba06767f4dcafec19f9b2293a1d';n=json.loads(raw);mpns=set(json.loads((base/'primary-facts.json').read_bytes())['exactParts']);ids={q['source_component_id'] for q in n if q['type']=='source_component' and q.get('manufacturer_part_number') in mpns};cids={q['pcb_component_id'] for q in n if q['type']=='pcb_component' and q['source_component_id'] in ids};unit=[q for q in n if q.get('source_component_id') in ids or q.get('pcb_component_id') in cids];cases=[];script=base/'audit-source-axes.py'
with tempfile.TemporaryDirectory() as td:
 t=Path(td);f=t/'unit.json';out=t/'out.json'
 for name in ['wrong-axis','duplicate-pin-number','wrong-DDR-ball-name']:
  rows=json.loads(json.dumps(unit));bad='RT0402BRB072KL'
  if name=='wrong-axis':next(q for q in rows if q['type']=='pcb_component' and q['source_component_id']=='source_component_46')['rotation']=90
  elif name=='duplicate-pin-number':next(q for q in rows if q['type']=='source_port' and q['source_component_id']=='source_component_46' and q['pin_number']==2)['pin_number']=1
  else:next(q for q in rows if q['type']=='source_port' and q['source_component_id']=='source_component_1' and q['pin_number']==1)['name']='T1';bad='MT41K512M16VRP-107 IT:P'
  b=json.dumps(rows).encode();f.write_bytes(b);r=subprocess.run([sys.executable,str(script),str(f),str(out),'--expected-sha256',hashlib.sha256(b).hexdigest()],capture_output=True);assert r.returncode and not out.exists() and bad.encode() in r.stderr;cases.append(dict(case=name,rejectedBeforeReportForExpectedPart=True))
a.receipt.write_text(json.dumps(dict(tests=cases,checkerSha256=hashlib.sha256(script.read_bytes()).hexdigest(),testScriptSha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),manufacturingApproval=False),indent=2)+'\n')
