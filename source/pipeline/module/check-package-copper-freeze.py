"""Compare physical packaged pours to the existing immutable native baseline.

Adjoining outline partitions and doubled zero-width seams are representation;
finite copper changes remain forbidden. No baseline or manifest is rewritten.
"""
import argparse,gzip,json,sys,importlib.util,hashlib
from pathlib import Path
from collections import defaultdict
from shapely.geometry import Polygon,box
from shapely.ops import unary_union
R=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('freeze',R/'check-ddr-freeze.py');freeze=importlib.util.module_from_spec(spec);spec.loader.exec_module(freeze)
sys.path.insert(0,str(R.parent/'checks'))
from ddr_cam import filled_region
parser=argparse.ArgumentParser();parser.add_argument('--package',type=Path,default=freeze.ROOT/'board-data.json');args=parser.parse_args()
baseline=json.loads(gzip.decompress((R/'frozen-inputs/baseline-model.json.gz').read_bytes()))
lock=json.loads((R/'ddr/frozen-layout.json').read_text());secondary=json.loads((R/'frozen-inputs/protected-secondary.json').read_text())
old=freeze.copper_net_names(baseline['pours'])
for w in secondary['windows']:
 assert freeze.digest(freeze.pour_geometry([q for q in old if q['layer']==w['layer']],w['box'],corridor=w['polygon']))==w['signature'], 'Immutable secondary reference baseline mismatch'
assert freeze.digest(freeze.pour_geometry(old,lock['protectedBoxMm']))==lock['signatures']['Reference and adjacent inner copper'], 'Immutable native baseline does not match the existing manifest'
package=freeze.copper_net_names(json.loads(args.package.read_text()))
def geometry(data,packaged):
 groups=defaultdict(list)
 for q in data:
  outer=q['outline'] if packaged else q['outer']
  g=Polygon([(v['x'],v['y']) for v in outer], [[(v['x'],v['y']) for v in h] for h in q.get('holes',[])])
  if not g.is_valid:g=filled_region(g)
  net='SD_PWR_ON' if q['net']=='SD_PWR_ON_OUT' else q['net']
  groups[(q['layer'],net)].append(g)
 return {key:unary_union(gs) for key,gs in groups.items()}
a=geometry(old,False);b=geometry(package['pours'],True)
windows=[dict(name='DDR',region=box(*lock['protectedBoxMm']),layer=None)]
windows += [dict(name=w['net'],region=Polygon([(v['x'],v['y']) for v in w['polygon']]),layer=w['layer']) for w in secondary['windows']]
failures=[];checks=0;max_area=0.;max_distance=0.
for w in windows:
 for key in a.keys()|b.keys():
  if w['layer'] and key[0]!=w['layer']:continue
  left=a.get(key,Polygon()).intersection(w['region']);right=b.get(key,Polygon()).intersection(w['region'])
  if left.is_empty and right.is_empty:continue
  area=left.symmetric_difference(right).area
  distance=float('inf') if left.is_empty!=right.is_empty else left.hausdorff_distance(right)
  max_area=max(max_area,area);max_distance=max(max_distance,distance);checks+=1
  if area>1e-10 or distance>1e-9:failures.append(dict(window=w['name'],layer=key[0],net=key[1],changedAreaMm2=area,hausdorffMm=distance))
if failures:
 print('FAIL physical packaged copper freeze:',json.dumps(failures[:12]));raise SystemExit(1)
(R/'dist/package-copper-freeze.json').write_text(json.dumps(dict(passed=True,checks=checks,maxChangedAreaMm2=max_area,maxHausdorffMm=max_distance,packageSha256=hashlib.sha256(args.package.read_bytes()).hexdigest(),baselineSha256=hashlib.sha256((R/'frozen-inputs/baseline-model.json.gz').read_bytes()).hexdigest(),checkerSha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()),indent=2)+'\n')
print('PASS physical packaged copper freeze:',checks,'net/layer/window checks; max changed area',max_area,'mm2; max distance',max_distance,'mm. Existing immutable baseline retained.')
