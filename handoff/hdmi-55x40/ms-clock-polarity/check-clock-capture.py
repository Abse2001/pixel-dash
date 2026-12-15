#!/usr/bin/env python3
"""Check a captured tilcdc register dump; does not access hardware or write MMIO."""
import argparse,json,re
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__);p.add_argument('capture',type=Path);a=p.parse_args();text=a.capture.read_text()
def field(name):
 lines=[line for line in text.splitlines()if line.startswith(name+':')]
 if len(lines)!=1:raise ValueError('Need exactly one readback line for '+name)
 match=re.fullmatch(re.escape(name)+r':\s+([0-9a-fA-F]{8})\s*',lines[0])
 if not match:raise ValueError('Need an eight-hex readback for '+name)
 return int(match[1],16)
try:
 timing=field('LCDC_RASTER_TIMING_2_REG');ctrl=field('LCDC_RASTER_CTRL_REG');mask=0x03400000
 passed=bool(ctrl&1)and timing&mask==mask
 r={'passed':passed,'rasterEnabled':bool(ctrl&1),'timing2':f'0x{timing:08x}','polarityMask':f'0x{timing&mask:08x}','expectedMask':'0x03400000','scope':'Readback-content arithmetic only. Operator must bind actual board/image/time/capture provenance. Not pin51 timing, EP65/die-VSS, receiver threshold or manufacturing qualification.','hardwareProvenanceVerified':False}
except ValueError as e:r={'passed':False,'error':str(e),'hardwareProvenanceVerified':False}
print(json.dumps(r));raise SystemExit(0 if r['passed']else 1)
