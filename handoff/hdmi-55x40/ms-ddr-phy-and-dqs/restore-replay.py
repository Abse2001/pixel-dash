#!/usr/bin/env python3
import argparse,gzip,hashlib,shutil,sys
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--python',default=sys.executable);a=p.parse_args();assert not a.output.exists();base=Path(__file__).resolve().parent;inp=base.parent/'ms-ddr-configuration/actual-cases/inputs';(a.output/'si').mkdir(parents=True);(a.output/'ddr').mkdir()
for name in('ddr_si3.py','zo_fd.py'):shutil.copyfile(inp/'si'/name,a.output/'si'/name)
for q in(inp/'ddr').glob('*.gz'):(a.output/'ddr'/q.stem).write_bytes(gzip.decompress(q.read_bytes()))
shutil.copyfile(base/'source/dqs_actual_ms.py',a.output/'si/dqs_actual_ms.py');assert hashlib.sha256((a.output/'si/dqs_actual_ms.py').read_bytes()).hexdigest()=='bc4a6e4c223cec65ce668f77f56a48ebb1752c36b8073c03d0df713c35678416';assert hashlib.sha256((a.output/'si/ddr_si3.py').read_bytes()).hexdigest()=='da98d729e865eba63b7d137c24b7fdaf2f91dcef81e764c2799ecbf61c4e7772'
s=(base/'source/run-bounded.py').read_text();n="'/workspace/hdmi-exact/venv/bin/python'";assert s.count(n)==1;s=s.replace(n,repr(a.python));(a.output/'run-bounded.py').write_text(s);print('STAGED ONLY; selected interpreter changes bounded-runner path only. Run:',a.python,str(a.output/'run-bounded.py'))
