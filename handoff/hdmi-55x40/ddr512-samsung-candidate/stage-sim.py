#!/usr/bin/env python3
from pathlib import Path
import sys,shutil,gzip
root=Path(__file__).resolve().parent;dest=Path(sys.argv[1]);assert not dest.exists();(dest/'si').mkdir(parents=True);(dest/'ddr').mkdir();(dest/'stock').mkdir();source=root/'si'
for n in ['ddr_samsung512.py','zo_fd.py']:shutil.copyfile(source/n,dest/'si'/n)
for p in(source/'inputs').glob('*.gz'):(dest/'ddr'/p.stem).write_bytes(gzip.decompress(p.read_bytes()))
shutil.copyfile(source/'case-contract.json',dest/'case-contract.json');shutil.copyfile(source/'run-bounded.py',dest/'run-bounded.py');(dest/'stock/solver.log').write_bytes(gzip.decompress((source/'stock-coverage-source.log.gz').read_bytes()));print('Staged only. Run:',sys.executable,dest/'run-bounded.py');print('Then validate:',sys.executable,source/'check-actual-completion.py',dest,dest/'stock')
