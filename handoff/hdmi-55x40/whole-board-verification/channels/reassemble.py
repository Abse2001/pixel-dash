#!/usr/bin/env python3
"""Reassemble and verify the saved channel evidence, without extracting/executing it."""
import argparse,hashlib,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args()
base=Path(__file__).resolve().parent;m=json.loads((base/'archive-parts.json').read_text())
if a.out.exists():raise SystemExit('Choose a new output path; existing files are preserved.')
h=hashlib.sha256();size=0
with a.out.open('xb') as out:
 for row in m['parts']:
  name=Path(row['file']);assert name.name==str(name)
  b=(base/'archive-parts'/name).read_bytes();assert len(b)==row['bytes'] and hashlib.sha256(b).hexdigest()==row['sha256']
  out.write(b);h.update(b);size+=len(b)
assert h.hexdigest()==m['archiveSha256'] and size==m['archiveBytes']
print(json.dumps({'verified':True,'bytes':size,'sha256':h.hexdigest(),'archive':str(a.out)}))
