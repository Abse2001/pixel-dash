"""Exact preservation of all preexisting signal pour geometry and RTC supply.
Power-feed additions may clear only other unprotected power/ground planes.
Independent native, hard/reference preservation, clearance and DC still required.
"""
import json,sys,hashlib
from pathlib import Path
from collections import defaultdict
from shapely.geometry import Polygon
from shapely.ops import unary_union
D=Path('/workspace/cm4-hdmi-preserved');B=D/'models/clock-de-rtc-preserved';M=D/'models'/sys.argv[1];mutable={'VIN_5V','VSYS','VDD_3V3','VDD_1V8','VDD_CORE','VDD_MPU','VDDS_DDR','CM4_3V3','CM4_1V8','GPIO_IO','GPIO_1V8','PMIC_LDO2','GND'}
def load(path):
 d=defaultdict(list)
 for p in json.loads(path.read_text()):
  if p['net'] in mutable:continue
  d[(p['layer'],p['net'])].append(Polygon([(v['x'],v['y']) for v in p['outer']], [[(v['x'],v['y']) for v in h] for h in p['holes']]))
 return {k:unary_union(v) for k,v in d.items()}
a,b=load(B/'pours.json'),load(M/'pours.json');diff=[]
for k in a.keys()|b.keys():
 area=a.get(k,Polygon()).symmetric_difference(b.get(k,Polygon())).area
 if area>1e-9:diff.append(dict(layer=k[0],net=k[1],changedAreaMm2=area))
r=dict(pass_=not diff,base=str(B),checkedLayerNetPairs=len(a),differences=diff,circuitSha256=hashlib.sha256((M/'dist/module.circuit.json').read_bytes()).hexdigest(),scope='All preexisting signal pours and complete RTC supply geometry, independent of trace-vs-pour representation. No connectivity/DC/SI approval.');(M/'dist/signal-pour-preservation.json').write_text(json.dumps(r,indent=2));print(json.dumps(r));raise SystemExit(0 if r['pass_'] else 1)
