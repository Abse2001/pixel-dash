"""Audit actual native drills against all extracted foreign copper, without changing native bytes."""
import os,json,hashlib,math,time
from pathlib import Path
import argparse
parser=argparse.ArgumentParser();parser.add_argument('--work-root',type=Path,required=True);root=parser.parse_args().work_root;module=root/'project/source/pipeline/module';native=root/'restored/layout-zero-clearance.circuit.json';os.environ['FEASIBILITY_CIRCUIT']=str(native)
src=(module/'check-locked-routing-feasibility.py').read_text();scope={'__file__':str(module/'check-locked-routing-feasibility.py')};exec(compile(src.split('results=[];nets=')[0],str(module/'check-locked-routing-feasibility.py'),'exec'),scope)
from shapely.geometry import Point
c=scope['cj'];metal=scope['metal'];cx,cy=scope['cx'],scope['cy'];layers=scope['layers'];v=[x for x in c if x['type']=='pcb_via'];short=[];minclear=1e9;where=None
for q in v:
 x,y=q['x']+cx,q['y']+cy;radius=q['hole_diameter']/2;net=q['net_name'];pt=Point(x,y)
 for (ly,n),g in metal.items():
  if n==net:continue
  # net-shaped bounding box pruning, then exact point-to-copper distance minus actual bore radius
  a,b,d,e=g.bounds
  if x< a-.5 or x>d+.5 or y<b-.5 or y>e+.5:continue
  clearance=pt.distance(g)-radius
  if clearance<minclear:minclear=clearance;where={'via':q['pcb_via_id'],'foreignNet':n,'layer':ly}
  if clearance<.2-1e-6:short.append({'via':q['pcb_via_id'],'foreignNet':n,'layer':ly,'clearanceMm':clearance})
minwall=min((math.hypot(a['x']-b['x'],a['y']-b['y'])-(a['hole_diameter']+b['hole_diameter'])/2 for i,a in enumerate(v) for b in v[i+1:]),default=None)
result={'nativeSha256':hashlib.sha256(native.read_bytes()).hexdigest(),'extractorSha256':hashlib.sha256((module/'check-locked-routing-feasibility.py').read_bytes()).hexdigest(),'planSha256':hashlib.sha256((module/'plan.json').read_bytes()).hexdigest(),'minimumRequiredDrillMm':.15,'minimumRequiredDrillToForeignCopperMm':.2,'minimumActualDrillMm':min(q['hole_diameter'] for q in v),'viaCount':len(v),'minimumDrillWallToWallMm':minwall,'minimumDrillToForeignCopperMm':minclear,'minimumWitness':where,'drillToForeignCopperFindings':short,'passed':not short and min(q['hole_diameter'] for q in v)>=.15,'scope':'Native actual drills and foreign copper on all six layers; circle copper approximations use existing independent extractor. Does not cover all track/pad spacing or manufacturing signoff.'};(root/'checks/native-actual-drill-audit.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='drillToForeignCopperFindings'}));raise SystemExit(not result['passed'])
