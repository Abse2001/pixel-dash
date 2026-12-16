#!/usr/bin/env python3
"""Exercise actual init entrypoint against frozen reference wire bytes; no I2C access."""
import argparse,hashlib,json,re,subprocess,tempfile
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--script',type=Path,required=True);a=p.parse_args();base=Path(__file__).resolve().parent
ref=json.loads((base/'ms7210-reference-writes.json').read_text());assert len(ref['writes'])==50
expected=[(r&255,r>>8,v)for r,v in ref['writes']]
def capture(path):
 run=subprocess.run(['sh',str(path),'--bus','0','--dry-run','--no-reset'],check=True,text=True,capture_output=True)
 lines=[l for l in run.stdout.splitlines()if l.startswith('i2ctransfer ')]
 got=[]
 for line in lines:
  fields=line.split();assert fields[:4]==['i2ctransfer','-y','0','w3@0x2b'] and len(fields)==7
  got.append(tuple(int(v,16)for v in fields[4:]))
 return got,run.stdout
actual,out=capture(a.script);assert actual==expected,'Actual entrypoint wire bytes differ from authored LOW,HIGH,VALUE reference'
s=a.script.read_text();assert '"$lo" "$hi" "$val"'in s
with tempfile.TemporaryDirectory()as td:
 old=Path(td)/'old-init';old.write_text(s.replace('"$lo" "$hi" "$val"','"$hi" "$lo" "$val"'))
 rejected=capture(old)[0]!=expected
assert rejected,'Previous HIGH,LOW behavior was not rejected'
print(json.dumps(dict(passed=True,writesCompared=len(actual),actualEntrypointSha256=hashlib.sha256(a.script.read_bytes()).hexdigest(),referenceSha256=hashlib.sha256((base/'ms7210-reference-writes.json').read_bytes()).hexdigest(),dryRunSha256=hashlib.sha256(out.encode()).hexdigest(),oldHighLowNegativeRejected=rejected,hardwareAccessed=False)))
