"""Compact diagnostic using the real connectivity engine, before final full export replay."""
import argparse,json,os,sys,shutil,tempfile,hashlib
from pathlib import Path
from shapely import STRtree
p=argparse.ArgumentParser();p.add_argument('native',type=Path);p.add_argument('module',type=Path);p.add_argument('boundModule',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
with tempfile.TemporaryDirectory(prefix='ms-local-net-')as temp:
 t=Path(temp)
 for f in ['check-locked-routing-feasibility.py','native_pad_geometry.py']:shutil.copyfile(a.module/f,t/f)
 for f in ['plan.json','routes.json']:shutil.copyfile(a.boundModule/f,t/f)
 for f in ['ddr','frozen-inputs']:(t/f).symlink_to((a.boundModule/f).resolve(),target_is_directory=True)
 os.environ['FEASIBILITY_CIRCUIT']=str(a.native.resolve());sys.path.insert(0,str(t));ns={'__file__':str(t/'check-locked-routing-feasibility.py')}
 source=(t/'check-locked-routing-feasibility.py').read_text();exec(compile(source.split('results=[];nets=')[0],str(t/'check-locked-routing-feasibility.py'),'exec'),ns)
 metal=ns['metal'];names=sorted({net for _,net in metal if not net.startswith(('NC:','open:'))});splits={};shorts=[]
 for n in names:
  gs=ns['groups_for'](n)
  if len(gs)>1:splits[n]=[dict(terminals=g['terminals'],bounds={ly:m.bounds for ly,m in g['metal'].items()})for g in gs]
 for ly in ns['layers']:
  entries=[(n,g)for(l,n),g in metal.items()if l==ly];tree=STRtree([g for _,g in entries])
  for i,(net,g)in enumerate(entries):
   for j in tree.query(g,predicate='intersects'):
    if j<=i:continue
    other,h=entries[j]
    if other!=net:
     hit=g.intersection(h);shorts.append(dict(layer=ly,nets=[net,other],areaMm2=hit.area,bounds=hit.bounds))
 out=dict(scope=__doc__,nativeSha256=hashlib.sha256(a.native.read_bytes()).hexdigest(),netCount=len(names),disconnectedNets=splits,shorts=shorts,fullRealExportEntryPointPassed=False,manufacturingHold=True)
 a.output.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(dict(netCount=len(names),disconnectedNets={k:len(v)for k,v in splits.items()},shorts=shorts)))
