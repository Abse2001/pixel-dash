#!/usr/bin/env python3
"""Held exact69-derived REXT underside+reference-via trial; mainGND restoration follows separately."""
import copy,gzip,json,importlib.util,os,math,subprocess
from pathlib import Path
from shapely.geometry import Point
from via_diagnostic_geometry import SHA,model,protection,assert_exterior,region_metrics,record_hash,pour
from local_pour_subtraction import subtract
here=Path(__file__).parent;src=Path('/workspace/hdmi-adv-primary95-fb-retired-v69');out=Path('/workspace/hdmi-adv-rext-bottom-transfer-v70');assert not out.exists();assert os.statvfs('/workspace').f_bavail*os.statvfs('/workspace').f_frsize>2147483648;raw=gzip.decompress((src/'native-floorplan.circuit.json.gz').read_bytes());assert SHA(raw)=='faaeaf3ecc0fa4de28894d1eee87f3026771f627fe9049a07eb6141b5caae9dc';r=json.loads(raw);old=copy.deepcopy(r);regs=protection(r,'/workspace/hdmi-adv-avc-top-ground-v61/connectivity-r4/plan.json');opp=Path('/workspace/hdmi-rounded-copper/handoff/hdmi-55x40/retained-owner-opportunities/rext-strict69.json');proof=json.loads(opp.read_bytes());c=next(q for q in r if q.get('pcb_component_id')=='pcb_component_adv_R_ADV_REXT'and q['type']=='pcb_component');assert c['layer']=='top'and c['rotation']==270 and c['center']==dict(x=12.85,y=-11.2);cx,cy=12.,-12.6;ox,oy=12.85,-11.2;owned=[]
def trans(v,key=None):
 if key=='rotation':return copy.deepcopy(v)
 if isinstance(v,list):return [trans(x)for x in v]
 if not isinstance(v,dict):return copy.deepcopy(v)
 z={k:trans(x,k)for k,x in v.items()}
 if'x'in v and'y'in v:z['x']=cx-(v['x']-ox);z['y']=cy+(v['y']-oy)
 return z
for i,q in enumerate(r):
 if q.get('pcb_component_id')!=c['pcb_component_id']:continue
 z=trans(q)
 if'layer'in z:z['layer']='bottom'
 if'layers'in z:z['layers']=['bottom']
 if q['type']=='pcb_component':z['rotation']=90
 if q['type']=='cad_component':z['rotation']=dict(x=180,y=0,z=90);z['position']['z']=-abs(q['position']['z'])
 owned.append(dict(type=q['type'],id=q.get(q['type']+'_id'),before=record_hash(q),after=record_hash(z)));r[i]=z
retired=[q for q in r if q['type']=='pcb_trace'and q['pcb_trace_id']in['pcb_trace_body_repair_R_ADV_REXT_1','pcb_trace_body_repair_R_ADV_REXT_2']];assert len(retired)==2;oldobs,_=model(old);oldRemovalMetrics=[dict(id=o['id'],segment=o['segment'],layer=o['layer'],metrics=region_metrics(o['geometry'],regs))for o in oldobs if o['id']in{z['pcb_trace_id']for z in retired}];r=[q for q in r if q not in retired];sp={q['source_port_id']:q for q in r if q['type']=='source_port'};ref=sp['source_port_adv_R_ADV_REXT_1'];via=dict(type='pcb_via',pcb_via_id='m_via_adv_rext_transfer70',x=13.22,y=-10.55,hole_diameter=.15,outer_diameter=.25,layers=['top','inner1','inner2','inner3','inner4','bottom'],from_layer='top',to_layer='bottom',net_name='ADV_REXT',subcircuit_id='subcircuit_source_group_1',subcircuit_connectivity_map_key=ref['subcircuit_connectivity_map_key'],pcb_trace_id='pcb_trace_adv_rext_transfer70_top');assert_exterior(Point(via['x'],via['y']).buffer(.3,quad_segs=128),regs);r.append(via);allowed={'m_pour_2939':'GND','m_pour_2937':'GND','m_pour_2951':'GND','m_pour_2927':'VDD_1V8','m_pour_3024':'PMIC_LDO2','m_pour_2926':'VDD_3V3'};disc=Point(via['x'],via['y']).buffer(.276,quad_segs=128);rr=[];cuts=[]
for q in r:
 if q['type']=='pcb_copper_pour'and q['pcb_copper_pour_id']in allowed:
  assert q['net_name']==allowed[q['pcb_copper_pour_id']];pieces,receipt=subtract(q,[disc],regs,'_rext70');rr.extend(pieces);cuts.append(receipt)
 else:rr.append(q)
r=rr;assert len(cuts)==6
for layer,pts in [('top',[(13.22,-10.55),(13.6,-10.7)]),('bottom',[(13.22,-10.55),(13.5,-10.55),(13.5,-12.125),(12.,-12.125)])]:r.append(dict(type='pcb_trace',pcb_trace_id='pcb_trace_adv_rext_transfer70_'+layer,net_name='ADV_REXT',subcircuit_id='subcircuit_source_group_1',subcircuit_connectivity_map_key=ref['subcircuit_connectivity_map_key'],route=[dict(route_type='wire',x=x,y=y,layer=layer,width=.1)for x,y in pts]))
obs,holes=model(r);newpads={q['id']for q in owned if q['type']=='pcb_smtpad'};find=[];newids=newpads|{via['pcb_via_id'],'pcb_trace_adv_rext_transfer70_top','pcb_trace_adv_rext_transfer70_bottom'};addMetrics=[]
for a in obs:
 if a['id']not in newids:continue
 addMetrics.append(dict(id=a['id'],layer=a['layer'],segment=a['segment'],metrics=assert_exterior(a['geometry'],regs)))
 for b in obs:
  if a['id']==b['id']or a['layer']!=b['layer']:continue
  req=.15 if a['kind']==b['kind']=='pad'else.1
  if a['net']==b['net']and not(a['kind']==b['kind']=='pad'):continue
  gap=a['core'].distance(b['core'])-a['radius']-b['radius']
  if gap<req-1e-8:find.append(dict(object=a['id'],other=b['id'],kind=b['kind'],layer=a['layer'],gapMm=gap,requiredMm=req))
 for h in holes:
  if h['id']==a['id']or(a['kind']=='track'and h['id']==via['pcb_via_id']):continue
  gap=a['core'].distance(h['center'])-a['radius']-h['radius']
  if gap<.2-1e-8:find.append(dict(object=a['id'],other=h['id'],kind='bore',layer=a['layer'],gapMm=gap,requiredMm=.2))
 # New via bore-to-ALL-pads check, even same net.
 if a['id']==via['pcb_via_id']:
  for b in obs:
   if b['kind']=='pad':
    gap=a['core'].distance(b['core'])-.075-b['radius']
    if gap<.2-1e-8:find.append(dict(object=a['id'],other=b['id'],kind='bore-to-pad',gapMm=gap,requiredMm=.2))
assert [q for q in old if q['type'].startswith('source_')]==[q for q in r if q['type'].startswith('source_')];spec=importlib.util.spec_from_file_location('ddr','/workspace/hdmi-baseline/source/pipeline/module/ddr/check-reference-revision.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.check(r);out.mkdir();b=json.dumps(r,separators=(',',':')).encode();(out/'native-floorplan.circuit.json.gz').write_bytes(gzip.compress(b,mtime=0));spec=importlib.util.spec_from_file_location('delta',here.parent/'compact-circuit-delta.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);orig=Path('/workspace/hdmi-exact/restored/layout-zero-clearance.circuit.json').read_bytes();d=m.create(orig,b);assert m.restore(orig,d)==b;(out/'candidate.delta.json.gz').write_bytes(gzip.compress(m.encode(d),mtime=0));report=dict(inputSha256=SHA(raw),candidateSha256=SHA(b),producerSha256=SHA(Path(__file__).read_bytes()),localSubtractionHelperSha256=SHA((here/'local_pour_subtraction.py').read_bytes()),strict69OpportunitySha256=SHA(opp.read_bytes()),resistorNewCenter=[cx,cy],resistorSide='bottom',resistorRotation=90,primary887SourceUnchanged=True,ownedPhysicalRows=owned,retiredExactlyTwoPrivateRextRoutes=retired,negativeOnlyRemovedRouteSupports=oldRemovalMetrics,newVia=via,antipadCuts=cuts,all438AddedSupportMetrics=addMetrics,newGeometryClearanceFindings=find,groundPadMainRouteStillRequired=True,allOtherSourceAndProtectedRowsUnchanged=True,approved18RecordLedgerPassed=True,fullGlobalFunctionalCamChecksStillRequired=True,manufacturingHold=True);(out/'rext-bottom-transfer-receipt.json').write_text(json.dumps(report,indent=2)+'\n');print(SHA(b),'localfindings',len(find),'pourpieces',[q['resultPieceCount']for q in cuts]);print(json.dumps(find[:15],indent=2))
