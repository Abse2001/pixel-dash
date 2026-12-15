import os,json,hashlib
from pathlib import Path
import argparse
parser=argparse.ArgumentParser();parser.add_argument('--work-root',type=Path,required=True);root=parser.parse_args().work_root;m=root/'project/source/pipeline/module';native=root/'restored/layout-zero-clearance.circuit.json';os.environ['FEASIBILITY_CIRCUIT']=str(native)
s=(m/'check-locked-routing-feasibility.py').read_text().split('hard={k:unary_union(gs)')[0];s=s.replace('def add(pool,ly,net,g):','primitive_records=[]\ndef add(pool,ly,net,g):\n primitive_records.append((ly,net,g,q["type"],q.get(q["type"]+"_id")))')
g={'__file__':str(m/'check-locked-routing-feasibility.py')};exec(compile(s,str(m/'check-locked-routing-feasibility.py'),'exec'),g)
from shapely import STRtree
from shapely.geometry import Point,box
records=g['primitive_records'];tree=STRtree([x[2] for x in records]);findings=[];scoped=[];mins={};via=[q for q in g['cj'] if q['type']=='pcb_via']
for v in via:
 x,y=v['x']+g['cx'],v['y']+g['cy'];p=Point(x,y);r=v['hole_diameter']/2
 for i in tree.query(box(x-.4,y-.4,x+.4,y+.4)):
  ly,n,shape,kind,ident=records[i]
  if n==v['net_name']:continue
  d=p.distance(shape)-r;cat=kind+(' inner' if ly.startswith('inner') else ' outer');mins[cat]=min(mins.get(cat,100),d)
  if d<.2-1e-6:
   historical=kind=='pcb_trace' or (ly.startswith('inner') and kind in ('pcb_via','pcb_copper_pour'))
   row={'viaId':v['pcb_via_id'],'foreignRecord':ident,'foreignNet':n,'layer':ly,'kind':kind,'drillClearanceMm':d,'historicalScope':historical};findings.append(row)
   if historical:scoped.append(row)
out={'nativeSha256':hashlib.sha256(native.read_bytes()).hexdigest(),'ruleMm':.2,'toleranceMm':1e-6,'allPrimitiveFindingCount':len(findings),'historicalScopeFindingCount':len(scoped),'historicalScope':'foreign-net traces all layers, inner-layer pours and inner-layer via lands only; excludes outer pads/pours/vialands','categoryMinimumMm':mins,'historicalScopeFindings':scoped,'broaderFindings':findings,'scope':'Record-classified exact/native polygon and segmented round-trace extraction. Foreign pad/via circles use existing32-segment extractor; broader results are category diagnostics pending applicable supplier rule interpretation, not manufacturing approval.'};(root/'checks/scoped-native-drill-audit.json').write_text(json.dumps(out,indent=2)+'\n');print({k:v for k,v in out.items() if k not in ('broaderFindings','historicalScopeFindings')})
