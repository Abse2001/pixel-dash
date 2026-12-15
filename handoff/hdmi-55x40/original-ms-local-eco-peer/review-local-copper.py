import json,gzip,hashlib,importlib.util
from pathlib import Path
from shapely.geometry import Polygon,LineString,box
from shapely.affinity import translate
from shapely.ops import unary_union
H=lambda b:hashlib.sha256(b).hexdigest();C=lambda q:json.dumps(q,sort_keys=True,separators=(',',':')).encode()
base=Path('/workspace/hdmi-ms-release-fix/handoff/hdmi-55x40/ms7210-minimal-clearance');sp=importlib.util.spec_from_file_location('geo',base/'local-copper-geometry.py');g=importlib.util.module_from_spec(sp);sp.loader.exec_module(g)
def read_native(p):
 b=p.read_bytes()if p.exists()else p.with_suffix(p.suffix+'.gz').read_bytes();return gzip.decompress(b)if b[:2]==b'\x1f\x8b'else b
raw0=gzip.decompress(Path('/workspace/hdmi-exact/restored/layout-zero-clearance.circuit.json.gz').read_bytes());raw2=read_native(Path('/workspace/hdmi-ms-minimal-translation-v2/candidate.circuit.json'));raw=Path('/workspace/hdmi-ms-minimal-copper-v1/candidate.circuit.json').read_bytes();assert H(raw)=='0358325dfe7f9a7a8fe83c2debec515e78fcc67b116538006375706b11b8f64a';old=json.loads(raw0);before=json.loads(raw2);new=json.loads(raw);key=lambda q:(q['type'],q.get(q['type']+'_id'));a={key(q):q for q in before};b={key(q):q for q in new};oldmap={key(q):q for q in old};assert len(a)==len(before)and len(b)==len(new)
removed=[q for k,q in a.items()if k not in b];added=[q for k,q in b.items()if k not in a];changed=[(v,b[k])for k,v in a.items()if k in b and v!=b[k]]
assert len(removed)==5 and len(added)==8 and len(changed)==5
assert all(q['type']=='pcb_trace'and q['net_name']=='CM4_3V3'for q in removed)
assert all(x['type']=='pcb_copper_pour'and y['type']=='pcb_copper_pour'and x['net_name']==y['net_name']for x,y in changed)
assert {q['net_name']for q in added}=={'CM4_3V3','GND','HDMI_3V3','VIN_5V','HDMI0_SCL','VDD_3V3'}
freezeTypes={'source_port','source_trace','source_net','pcb_via','pcb_hole','pcb_plated_hole','pcb_board'}
assert [q for q in before if q['type']in freezeTypes]==[q for q in new if q['type']in freezeTypes]
ddr=lambda n:n.startswith('DDR_')or n.startswith('VREF')or n=='VDDS_DDR'
ddrrows=[q for q in old if q['type']in {'pcb_trace','pcb_via','pcb_copper_pour'}and ddr(q.get('net_name',''))]
assert all(b.get(key(q))==q for q in ddrrows)
planes=[q for q in old if q['type']=='pcb_copper_pour'and q.get('net_name')in {'GND','VDDS_DDR'}];assert all(b.get(key(q))==q for q in planes)
chip=next(q for q in old if q['type']=='source_component'and q.get('name')=='U_HDMI');pc=next(q for q in old if q['type']=='pcb_component'and q.get('source_component_id')==chip['source_component_id']);owned=[q for q in old if q.get('pcb_component_id')==pc['pcb_component_id']or q.get('source_component_id')==chip['source_component_id']];assert all(b.get(key(q))==q for q in owned)
tmds=[q for q in old if q['type']in {'pcb_trace','pcb_via','pcb_copper_pour'}and any(t in q.get('net_name','').upper()for t in ['HDMI0_TX','HDMI0_CLK'])];assert len(tmds)>0 and all(b.get(key(q))==q for q in tmds)
cu,_,_=g.context(before);ddrCopper=unary_union([q['core'].buffer(q['radius'],quad_segs=64)if q['radius']else q['core']for q in cu if q['kind']!='pour'and ddr(q['net'])]);ddrGuard=ddrCopper.buffer(.5,quad_segs=64)
module=Path('/workspace/hdmi-rounded-copper/source/pipeline/module');sec=json.loads((module/'frozen-inputs/protected-secondary.json').read_text());f=json.loads((module/'ddr/frozen-layout.json').read_text());broad=translate(box(*f['protectedBoxMm']),50.2,-17);windows=unary_union([translate(Polygon([(v['x'],v['y'])for v in w['polygon']]),50.2,-17)for w in sec['windows']]);assert len(sec['windows'])==436
tracegeom=lambda q:unary_union([LineString([(u['x'],u['y']),(v['x'],v['y'])]).buffer(max(u['width'],v['width'])/2,quad_segs=64)for u,v in zip(q['route'],q['route'][1:])if u['route_type']==v['route_type']=='wire'])
poly=lambda q:Polygon([(v['x'],v['y'])for v in q['brep_shape']['outer_ring']['vertices']], [[(v['x'],v['y'])for v in h['vertices']]for h in q['brep_shape'].get('inner_rings',[])])
metrics=[]
for operation,q,geom in [('added',q,tracegeom(q))for q in added]+[('removed',q,tracegeom(q))for q in removed]+[('pourRemoved',x,poly(x).difference(poly(y)))for x,y in changed]:
 assert not geom.intersects(ddrGuard)and not geom.intersects(windows),(operation,key(q),'protected')
 metrics.append(dict(operation=operation,id=q.get(q['type']+'_id'),net=q['net_name'],actualDdrCopperDistanceMm=geom.distance(ddrCopper),intersectionActualDdrPlusPoint5Mm2=geom.intersection(ddrGuard).area,intersection436AllLayerSecondaryMm2=geom.intersection(windows).area,intersectionHistoricalBroadBoxMm2=geom.intersection(broad).area))
out=dict(scope='Independent actual local-ECO row and copper-delta audit; historical broad-box failure not waived',basisOriginalSha256=H(raw0),translationV2Sha256=H(raw2),currentNativeSha256=H(raw),originalDdrRowsByteUnchanged=len(ddrrows),originalGndAndDdrPourRowsByteUnchanged=len(planes),originalHdmiOwnedRowsByteUnchanged=len(owned),originalTmdsRowsByteUnchanged=len(tmds),allOriginalViasHolesBoardAndLogicalPortsUnchanged=True,removedTraceIds=[q['pcb_trace_id']for q in removed],addedTraceIds=[q['pcb_trace_id']for q in added],changedPourIds=[x['pcb_copper_pour_id']for x,y in changed],deltaMetrics=metrics,protectedSecondaryWindows=436,legacyHistoricalFreezePassed=False,legacyBaselineFailuresReportedByCoordinator=87,noBlanketDdrOrElectricalPass=True,manufacturingApproval=False)
p=Path('/workspace/hdmi-carrier-ldo/handoff/hdmi-55x40/original-ms-local-eco-peer/local-copper-review.json');p.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:out[k]for k in ['currentNativeSha256','originalDdrRowsByteUnchanged','originalGndAndDdrPourRowsByteUnchanged','originalHdmiOwnedRowsByteUnchanged','originalTmdsRowsByteUnchanged']}))
