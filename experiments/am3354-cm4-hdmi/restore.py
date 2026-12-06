"""Restore an unqualified review model into a new directory, never production."""
from pathlib import Path
import gzip,shutil,sys
R=Path(__file__).resolve().parent
if len(sys.argv)!=2:raise SystemExit('Usage: python3 restore.py /tmp/new-review-directory')
out=Path(sys.argv[1]).resolve()
if out.exists():raise SystemExit('Refusing to overwrite an existing directory')
out.mkdir(parents=True)
for p in (R/'snapshot').rglob('*'):
 if not p.is_file():continue
 rel=p.relative_to(R/'snapshot');target=out/rel
 if p.suffix=='.gz':target=target.with_suffix('')
 target.parent.mkdir(parents=True,exist_ok=True)
 if p.suffix=='.gz':target.write_bytes(gzip.decompress(p.read_bytes()))
 else:shutil.copy2(p,target)
print('Restored UNQUALIFIED experimental model:',out)
print('Native connectivity is expected to FAIL on six open nets. Do not fabricate.')
