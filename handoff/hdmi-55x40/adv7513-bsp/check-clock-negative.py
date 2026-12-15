#!/usr/bin/env python3
"""Run the actual static BSP verifier on an isolated wrong-clock DTB copy."""
import argparse,tempfile,subprocess,struct,json,hashlib,sys
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('build_output',type=Path);p.add_argument('report',type=Path);a=p.parse_args();src=a.build_output.resolve();root=Path(__file__).resolve().parents[3]
with tempfile.TemporaryDirectory(prefix='adv-clock-negative-',dir=src.parent) as td:
 n=Path(td)
 for name in ['build','target','host']:(n/name).symlink_to(src/name,target_is_directory=True)
 images=n/'images';images.mkdir()
 for file in (src/'images').iterdir():
  if file.is_file() and file.name not in ['bsp-validation.json','am3354-cm4.dtb']:(images/file.name).symlink_to(file)
 data=(src/'images/am3354-cm4.dtb').read_bytes();old=struct.pack('>I',25175);assert data.count(old)==1
 (images/'am3354-cm4.dtb').write_bytes(data.replace(old,struct.pack('>I',74250)))
 r=subprocess.run([sys.executable,str(root/'software/am3354-cm4-adv7513-vga/verify.py'),'--output',str(n)],capture_output=True)
 d=json.loads((images/'bsp-validation.json').read_text());failures=[x for x in d['checks'] if not x['passed']]
 passed=r.returncode!=0 and any(x['check']=='Linux tilcdc pixel clock capped at 25.175 MHz' for x in failures)
 out={'exitCode':r.returncode,'deliberatelyChanged':'Compiled DTB max-pixelclock25175→74250 without changing source/image','failures':failures,'passedNegativeControl':passed,'originalDtbSha256':hashlib.sha256(data).hexdigest(),'manufacturingApproval':False}
 a.report.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out));raise SystemExit(not passed)
