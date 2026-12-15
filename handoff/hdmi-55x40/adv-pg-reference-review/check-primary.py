#!/usr/bin/env python3
"""Independent primary pin/land review of four source-only ICs and rotated bottom LT3045."""
import argparse,json,pathlib,hashlib
p=argparse.ArgumentParser();p.add_argument('input',type=pathlib.Path);p.add_argument('report',type=pathlib.Path);p.add_argument('--ldo-trial',action='store_true');a=p.parse_args()
r=json.loads(a.input.read_bytes());src={q['source_component_id']:q for q in r if q['type']=='source_component'};sp={q['source_port_id']:q for q in r if q['type']=='source_port'};pp={q['pcb_port_id']:q for q in r if q['type']=='pcb_port'}
checks=0;errors=[]
def check(ok,msg):
 global checks
 checks+=1
 if not ok:errors.append(msg)
# Physical TOP coordinates independently transcribed from primary land drawings.
# LTC drawing p18 lower right is BOTTOM; mirror X to the actual top-view marks.
ltc=[(-1.4,.75,.7,.25),(-1.4,.25,.7,.25),(-1.4,-.25,.7,.25),(-1.4,-.75,.7,.25),(-.75,-1.4,.25,.7),(-.25,-1.4,.25,.7),(.25,-1.4,.25,.7),(.75,-1.4,.25,.7),(1.4,-.75,.7,.25),(1.4,-.25,.7,.25),(1.4,.25,.7,.25),(1.4,.75,.7,.25),(.75,1.4,.25,.7),(.25,1.4,.25,.7),(-.25,1.4,.25,.7),(-.75,1.4,.25,.7),(0,0,1.45,1.45)]
tmux=[(-.75,.6,.7,.2),(-.8,.2,.6,.2),(-.8,-.2,.6,.2),(-.8,-.6,.6,.2),(-.6,-1.2,.2,.6),(-.2,-1.2,.2,.6),(.2,-1.2,.2,.6),(.6,-1.2,.2,.6),(.8,-.6,.6,.2),(.8,-.2,.6,.2),(.8,.2,.6,.2),(.8,.6,.6,.2),(.6,1.2,.2,.6),(.2,1.2,.2,.6),(-.2,1.2,.2,.6),(-.6,1.2,.2,.6)]
lvc=[(-1.1,.65,.95,.4),(-1.1,0,.95,.4),(-1.1,-.65,.95,.4),(1.1,-.65,.95,.4),(1.1,.65,.95,.4)]
# DD10 p2 TOP vertical reference; long-axis drawing p29 TOPpin1bottomleft
# rotated270CCW gives pin1lefttop. BOTTOM mirrors X AFTER that rotation.
ldo=[(-1.425,1,.7,.25),(-1.425,.5,.7,.25),(-1.425,0,.7,.25),(-1.425,-.5,.7,.25),(-1.425,-1,.7,.25),(1.425,-1,.7,.25),(1.425,-.5,.7,.25),(1.425,0,.7,.25),(1.425,.5,.7,.25),(1.425,1,.7,.25),(0,0,1.65,2.38)]
definitions={
 'REF_LTC2962':('LTC2962HUD#TRPBF',(-5,5),(3.1,3.1),0,'RDIS MR DVCC VCC RST GND RT PG4 PG3 PG2 PG1 REF V4 V3 V2 V1 EP_GND'.split(),ltc),
 'REF_TMUX1511':('TMUX1511RSVR',(5,5),(1.9,2.7),0,'SEL1 S1 D1 SEL2 S2 D2 NC GND D3 S3 SEL3 NC D4 S4 SEL4 VDD'.split(),tmux),
 'REF_LVC1G07':('SN74LVC1G07DCKR',(-5,-5),(1.4,2.15),0,'NC A GND Y VCC'.split(),lvc),
 'REF_LT3045':('LT3045IDD#TRPBF',(5,-5),(3.1,3.1),270,'IN IN EN_UV PG ILIM PGFB SET GND OUTS OUT EP_GND'.split(),ldo)}
if a.ldo_trial:definitions={'U_ADV_1V8':('LT3045IDD#TRPBF',(23,0),(3.1,3.1),270,definitions['REF_LT3045'][4],ldo)}
pcs={src[q['source_component_id']]['name']:q for q in r if q['type']=='pcb_component'}
if not a.ldo_trial:check(set(pcs)==set(definitions),'reference unique component set')
for name,(mpn,center,body,rot,functions,lands) in definitions.items():
 check(name in pcs,name+' exists')
 if name not in pcs:continue
 pc=pcs[name];sid=pc['source_component_id'];cid=pc['pcb_component_id'];side='bottom' if a.ldo_trial else 'top';cx,cy=center
 check(src[sid].get('manufacturer_part_number')==mpn,name+' exact MPN');check(pc['layer']==side and pc['rotation']==rot,name+' side/rotation');check(pc['center']==dict(x=cx,y=cy),name+' center');check((pc['width'],pc['height'])==body,name+' producer bare-package metadata (not flash-inclusive)' )
 pads=[q for q in r if q['type']=='pcb_smtpad' and q['pcb_component_id']==cid];check(len(pads)==len(lands),name+' pad count');pins=[]
 for q in pads:
  port=pp[q['pcb_port_id']];s=sp[port['source_port_id']];pin=s['pin_number'];pins.append(pin);check(type(pin)==int and 1<=pin<=len(lands),name+' pin range')
  if not type(pin)==int or not 1<=pin<=len(lands):continue
  dx,dy,w,h=lands[pin-1];x=cx+(-dx if side=='bottom' else dx);y=cy+dy
  check(max(abs(q['x']-x),abs(q['y']-y),abs(q['width']-w),abs(q['height']-h))<1e-8,name+' pin'+str(pin)+' primary land registration/dimensions')
  check(q['shape']=='rect' and q['layer']==side,name+' shape/layer');check(s['name']==functions[pin-1] and s['source_component_id']==sid and port['pcb_component_id']==cid,name+' pin'+str(pin)+' function/source binding');check(max(abs(port['x']-x),abs(port['y']-y))<1e-8 and port['layers']==[side],name+' PCB port registration/layer')
 check(sorted(pins)==list(range(1,len(lands)+1)),name+' unique physical pin coverage')
out=dict(scope=__doc__,inputSha256=hashlib.sha256(a.input.read_bytes()).hexdigest(),checkerSha256=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),checks=checks,errors=errors,passed=not errors,landEnvelopesAndPinMapOnly=True,
 CuCornerDeviation='Existing square-ended rectangular copper retained. TI RSV and DCK drawings specifyR.05 corners; LTC/DDlead-end and EP manufacturer profiles are not reproduced exactly. This envelope/pin review does not approve these deviations.',
 barePackageMetadataOnly=True,manufacturerBodyProtrusionAndFlashEnvelopeReviewed=False,pasteMaskStencilReviewed=False,physicalPackageFitPassed=False,fullBoardCamPassed=False,manufacturingApproval=False)
a.report.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'passed':not errors,'checks':checks,'errors':errors[:6]}));raise SystemExit(bool(errors))
