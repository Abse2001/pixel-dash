import gzip,json,shapely,numpy as np
from shapely.geometry import Polygon
from shapely.ops import unary_union
from pathlib import Path
root=Path.cwd();d=json.loads(gzip.decompress((root/'frozen-inputs/baseline-model.json.gz').read_bytes()));p=d['plan'];e=p['edge'];pitch=.05;nx=round((e['x1']-e['x0'])/pitch)+1;ny=round((e['y1']-e['y0'])/pitch)+1
X,Y=np.meshgrid(e['x0']+np.arange(nx)*pitch,e['y0']+np.arange(ny)*pitch)
power={'VIN_5V','VSYS','VDD_3V3','VDD_1V8','VDD_CORE','VDD_MPU','VDDS_DDR','CM4_3V3','CM4_1V8'};by={}
for q in d['pours']:
 by.setdefault(q['net'],[]).append(Polygon([(v['x'],v['y']) for v in q['outer']], [[(v['x'],v['y']) for v in r] for r in q['holes']]))
masks={}
for net,gs in by.items():
 g=unary_union(gs)
 if net=='GND':ground=shapely.contains_xy(g.buffer(-.1),X,Y);continue
 block=g.buffer(.32)
 if net in power:block=block.difference(g.buffer(-.64))
 masks[net]=shapely.contains_xy(block,X,Y)
import base64
(root/'frozen-inputs/feed-grid.json').write_text(json.dumps(dict(edge=e,pitch=pitch,nx=nx,ny=ny,ground=base64.b64encode(np.packbits(ground.ravel()).tobytes()).decode(),masks={n:base64.b64encode(np.packbits(a.ravel()).tobytes()).decode() for n,a in masks.items()})))
