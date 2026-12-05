"""Exercise preservation rejection with temporary candidates. Never modify the active board."""
import concurrent.futures,gzip,json,subprocess,tempfile,importlib.util
from pathlib import Path
R=Path(__file__).resolve().parent
baseline=json.loads(gzip.decompress((R/'frozen-inputs/baseline-model.json.gz').read_bytes()))
with tempfile.TemporaryDirectory(prefix='cm4-freeze-') as td:
 td=Path(td)
 for k in ('plan','pours','routes'):(td/(k+'.json')).write_text(json.dumps(baseline[k]))
 parts=json.loads(json.dumps(baseline['plan']));next(p for p in parts['parts'] if p['name'].startswith('C_HS_'))['x']+=.001
 (td/'moved-part.json').write_text(json.dumps(parts))
 routes=json.loads(json.dumps(baseline['routes']));routes['nets']['SD_CLK']['segs'][0]['pts'][0]['x']+=.001
 (td/'moved-sd.json').write_text(json.dumps(routes))
 plan=json.loads(json.dumps(baseline['plan']));s=json.loads((R/'frozen-inputs/protected-secondary.json').read_text())['segments'][0]
 plan['vias'].append({'name':'NEGATIVE_TEST','x':s['a']['x']+.01,'y':s['a']['y']+.01,'d':.3,'hole':.1,'net':'GND'})
 (td/'extra-drill.json').write_text(json.dumps(plan))
 spec=importlib.util.spec_from_file_location('freeze',R/'check-ddr-freeze.py');guard=importlib.util.module_from_spec(spec);spec.loader.exec_module(guard)
 copper=json.loads(json.dumps(baseline['pours']));window=json.loads((R/'frozen-inputs/protected-secondary.json').read_text())['windows'][0]
 removed=False
 for dx in (0,.2,-.2,.4,-.4):
  for dy in (0,.2,-.2,.4,-.4):
   x=(window['a']['x']+window['b']['x'])/2+dx;y=(window['a']['y']+window['b']['y'])/2+dy
   hole=[{'x':x+a,'y':y+b} for a,b in [(-.02,-.02),(.02,-.02),(.02,.02),(-.02,.02)]]
   target=next((q for q in copper if q['layer']==window['layer'] and all(guard.inside((v['x'],v['y']),q['outer']) and not any(guard.inside((v['x'],v['y']),h) for h in q['holes']) for v in hole)),None)
   if target is not None:target['holes'].append(hole);removed=True;break
  if removed:break
 assert removed,'No baseline reference copper available for rejection test'
 (td/'cut-reference.json').write_text(json.dumps(copper))
 cases=[('unchanged baseline','plan.json','routes.json',0,'PASS DDR FREEZE'),('one-micrometre DDR support move','moved-part.json','routes.json',1,'FAIL DDR FREEZE'),('one-micrometre SD route move','plan.json','moved-sd.json',1,'Unchanged high-speed routed copper: SD_CLK'),('new drill beside USB','extra-drill.json','routes.json',1,'New drill beside protected USB/SD/oscillator copper')]
 cases.append(('cut USB reference copper','plan.json','routes.json',1,'USB/SD/oscillator reference copper: USB0_DM'))
 def run(c):
  name,p,r,code,phrase=c
  pour='cut-reference.json' if name=='cut USB reference copper' else 'pours.json'
  q=subprocess.run(['python3',str(R/'check-ddr-freeze.py'),'--plan',str(td/p),'--routes',str(td/r),'--pours',str(td/pour)],text=True,capture_output=True)
  ok=q.returncode==code and phrase in q.stdout
  return dict(case=name,pass_=ok,exitCode=q.returncode,output=q.stdout+q.stderr)
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:results=list(ex.map(run,cases))
 for q in results:print(('PASS ' if q['pass_'] else 'FAIL ')+q['case'],flush=True)
 (R/'dist/freeze-negative-tests.json').write_text(json.dumps(results,indent=2)+'\n')
 if not all(q['pass_'] for q in results):raise SystemExit(1)
