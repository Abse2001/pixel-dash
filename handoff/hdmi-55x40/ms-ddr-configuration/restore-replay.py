#!/usr/bin/env python3
"""Restore exact compact stock inputs and regenerate the reviewed adapter; stage only by default."""
import argparse,gzip,hashlib,shutil,subprocess,sys
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--python',default=sys.executable);a=p.parse_args();assert not a.output.exists();base=Path(__file__).resolve().parent;packet=base/'actual-cases';stock=a.output/'stock';(stock/'si').mkdir(parents=True);(stock/'ddr').mkdir()
for q in(packet/'inputs/si').glob('*.py'):shutil.copyfile(q,stock/'si'/q.name)
for q in(packet/'inputs/ddr').glob('*.gz'):(stock/'ddr'/q.stem).write_bytes(gzip.decompress(q.read_bytes()))
(stock/'solver.log').write_bytes(gzip.decompress((packet/'stock-coverage-source.log.gz').read_bytes()));actual=a.output/'actual';subprocess.run([sys.executable,str(base/'build-actual-adapter.py'),str(stock),str(actual)],check=True)
assert hashlib.sha256((actual/'si/ddr_actual_ms.py').read_bytes()).hexdigest()=='c47a5af8f8f39e5f529f2acac5cd632ee55a7b18106e0d212f94d29293545a4e'
runner=(packet/'run-bounded.py').read_text();needle="'/workspace/hdmi-exact/venv/bin/python'";assert runner.count(needle)==1;runner=runner.replace(needle,repr(a.python));(actual/'run-bounded.py').write_text(runner)
print('STAGED ONLY. Numerical adapter unchanged; replay runner interpreter path explicitly selected:',a.python);print('Run:',a.python,str(actual/'run-bounded.py'));print('Validate:',sys.executable,str(base/'check-actual-completion.py'),str(actual),str(stock))
