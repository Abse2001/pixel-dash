import json,gzip,hashlib,importlib.util,math
from pathlib import Path
from shapely.geometry import Polygon
from shapely.ops import unary_union
root=Path.cwd();old=json.loads(gzip.decompress((root/'frozen-inputs/baseline-model.json.gz').read_bytes()))
spec=importlib.util.spec_from_file_location('freeze',root/'check-ddr-freeze.py');f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)
segments=[]
for net in ('USB0_DM','USB0_DP','SD_CLK','SD_CMD','SD_DAT0','SD_DAT1','SD_DAT2','SD_DAT3'):
 for s in old['routes']['nets'][net]['segs']:
  segments.extend(dict(net=net,layer=s['layer'],a=a,b=b,w=.1) for a,b in zip(s['pts'],s['pts'][1:]))
for s in old['plan']['paths']:
 if s['net'] in ('OSC0_IN','OSC0_OUT'):segments.extend(dict(net=s['net'],layer=s['layer'],a=a,b=b,w=s['w']) for a,b in zip(s['pts'],s['pts'][1:]))
normalized=[];gs={}
for p in old['pours']:gs.setdefault((p['layer'],p['net']),[]).append(Polygon([(q['x'],q['y']) for q in p['outer']], [[(q['x'],q['y']) for q in h] for h in p['holes']]))
for (ly,net),polys in gs.items():
 g=unary_union(polys)
 for p in g.geoms if hasattr(g,'geoms') else [g]:normalized.append(dict(layer=ly,net=net,outer=[dict(x=x,y=y) for x,y in list(p.exterior.coords)[:-1]],holes=[[dict(x=x,y=y) for x,y in list(h.coords)[:-1]] for h in p.interiors]))
def hull(points):
 points=sorted(set(points))
 def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
 lower=[];upper=[]
 for p in points:
  while len(lower)>=2 and cross(lower[-2],lower[-1],p)<=0:lower.pop()
  lower.append(p)
 for p in reversed(points):
  while len(upper)>=2 and cross(upper[-2],upper[-1],p)<=0:upper.pop()
  upper.append(p)
 return [dict(x=x,y=y) for x,y in lower[:-1]+upper[:-1]]
windows=[]
for s in segments:
 a,b=s['a'],s['b'];r=1+s['w']/2;rr=r/math.cos(math.pi/16)
 poly=hull([(p['x']+rr*math.cos((k+.5)*math.pi/8),p['y']+rr*math.sin((k+.5)*math.pi/8)) for p in (a,b) for k in range(16)])
 box=[min(p['x'] for p in poly),min(p['y'] for p in poly),max(p['x'] for p in poly),max(p['y'] for p in poly)];ly={'top':'inner1','bottom':'inner4'}[s['layer']]
 windows.append(dict(net=s['net'],layer=ly,box=box,a=a,b=b,radius=r,polygon=poly,signature=f.digest(f.pour_geometry([p for p in normalized if p['layer']==ly],box,corridor=poly))))
data=dict(segments=segments,windows=windows,rule='Retain USB, SD and oscillator copper and their reference copper in a corridor at least 1 mm beyond each trace edge (circumscribed capsules). Reuse original vias; no new drills in these windows.')
p=root/'frozen-inputs/protected-secondary.json';p.write_text(json.dumps(data,indent=1));m=root/'ddr/frozen-layout.json';d=json.loads(m.read_text());d['files']['source/pipeline/module/frozen-inputs/protected-secondary.json']=hashlib.sha256(p.read_bytes()).hexdigest();m.write_text(json.dumps(d,indent=2)+'\n')
