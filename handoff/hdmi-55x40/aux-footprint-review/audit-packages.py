#!/usr/bin/env python3
"""Independent source-pin and dimensional-envelope check, not routed-board DRC."""
import argparse,json,hashlib,pathlib
p=argparse.ArgumentParser();p.add_argument('input',type=pathlib.Path);p.add_argument('report',type=pathlib.Path);a=p.parse_args();raw=a.input.read_bytes();c=json.loads(raw);errors=[];checks=0
src={q['source_component_id']:q for q in c if q['type']=='source_component'};ports={q['source_port_id']:q for q in c if q['type']=='source_port'};pcbports={q['pcb_port_id']:q for q in c if q['type']=='pcb_port'}
specs={
'U_AUX_EFUSE':dict(mpn='TPS259470LRPWR',side='bottom',center=(-23.4,-11.4),body=(2.1,2.1),pins={1:'EN_UVLO',2:'OVLO',3:'AUXOFF',4:'FLT',5:'IN',6:'OUT',7:'DVDT',8:'GND',9:'ILM',10:'ITIMER'},pads=[(1,-.9,.7,.6,.3),(2,-.9,.225,.6,.25),(3,-.9,-.225,.6,.25),(4,-.9,-.7,.6,.3),(5,-.25,0,.3,2.4),(6,.25,0,.3,2.4),(7,.9,-.7,.6,.3),(8,.9,-.225,.6,.25),(9,.9,.225,.6,.25),(10,.9,.7,.6,.3),(1,-.725,.875,.25,.65),(4,-.725,-.875,.25,.65),(7,.725,-.875,.25,.65),(10,.725,.875,.25,.65)]),
'U_CARRIER_LIMIT':dict(mpn='TPS2553DBVR',side='bottom',center=(-16.3,8.3),body=(1.75,3.05),pins={1:'IN',2:'GND',3:'EN',4:'FAULT',5:'ILIM',6:'OUT'},pads=[(i,x,y,1.1,.6) for i,x,y in [(1,-1.3,.95),(2,-1.3,0),(3,-1.3,-.95),(4,1.3,-.95),(5,1.3,0),(6,1.3,.95)]]),
'U_CM4_3V3_PRECISE':dict(mpn='TPS62824ADMQR',side='top',center=(-17.3,11.6),body=(1.6,1.6),pins={1:'EN',2:'PG',3:'FB',4:'GND',5:'SW',6:'VIN'},pads=[(i,x,y,w,.25 if i<4 else .2) for i,x,y,w in [(1,-.65,.5,.6),(2,-.65,0,.6),(3,-.65,-.5,.6),(4,.45,-.5,1),(5,.45,0,1),(6,.45,.5,1)]])}
def ck(ok,msg):
 global checks
 checks+=1
 if not ok:errors.append(msg)
for name,s in specs.items():
 matches=[q for q in c if q['type']=='pcb_component' and src[q['source_component_id']]['name']==name];ck(len(matches)==1,name+' component count')
 if len(matches)!=1:continue
 pc=matches[0];sid=pc['source_component_id'];pid=pc['pcb_component_id'];ck(src[sid]['manufacturer_part_number']==s['mpn'],name+' exact MPN');ck(pc['layer']==s['side'] and pc['rotation']==0,name+' side/rotation');ck(tuple(pc['center'][k] for k in ('x','y'))==s['center'],name+' center');ck((pc['width'],pc['height'])==s['body'],name+' maximum body envelope')
 actualports={int(q['pin_number']):q['name'] for q in ports.values() if q['source_component_id']==sid};ck(actualports==s['pins'],name+' source pin functions')
 actual=[]
 for q in c:
  if q['type']!='pcb_smtpad' or q['pcb_component_id']!=pid:continue
  pp=pcbports[q['pcb_port_id']];sp=ports[pp['source_port_id']];i=int(sp['pin_number']);dx=q['x']-s['center'][0];dy=q['y']-s['center'][1];dx=-dx if s['side']=='bottom' else dx
  ck(q['shape']=='rect' and q['layer']==s['side'],name+' pad type/side');ck(pp['pcb_component_id']==pid and sp['source_component_id']==sid,name+' port component binding')
  # The L-shaped split lands intentionally share a source/pcb port; that port
  # is anchored to the first rectangle, not every same-pin copper rectangle.
  actual.append((i,round(dx,7),round(dy,7),q['width'],q['height']))
 ck(sorted(actual)==sorted(s['pads']),name+' top-view land dimensions and bottom mirroring')
report=dict(inputSha256=hashlib.sha256(raw).hexdigest(),checkerSha256=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),checks=checks,errors=errors,passed=not errors,reviewedComponents=list(specs),scope=__doc__,squareCornerCopperDeviation='Dimensional envelopes match TI land patterns. Native rectangle unions omit typical R0.05 corner rounding; no claim of exact rounded copper or stencil approval.',manufacturingApproval=False,fullBoardDrcPassed=False)
a.report.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'checks':checks,'errors':errors,'passed':not errors}));raise SystemExit(bool(errors))
