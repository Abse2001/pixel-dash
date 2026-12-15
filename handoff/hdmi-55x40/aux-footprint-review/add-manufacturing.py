#!/usr/bin/env python3
"""Strict AUX fragment-only manufacturing candidate; does not route or adopt a board."""
import argparse,json,hashlib,pathlib
from shapely.geometry import box
from shapely.ops import unary_union
p=argparse.ArgumentParser();p.add_argument('input',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args();raw=a.input.read_bytes();assert hashlib.sha256(raw).hexdigest()=='8e887c6822b5cb4856893269c8f0c4b6d376923be6b532a71d9b3ba70b5bf6ff','Unreviewed fragment';c=json.loads(raw);src={q['source_component_id']:q for q in c if q['type']=='source_component'};pc={src[q['source_component_id']]['name']:q for q in c if q['type']=='pcb_component'};names=['U_AUX_EFUSE','U_CARRIER_LIMIT','U_CM4_3V3_PRECISE'];ids={pc[n]['pcb_component_id'] for n in names};pads=[q for q in c if q['type']=='pcb_smtpad' and q['pcb_component_id'] in ids];assert len(pads)==26
# TI permits NSMD as an alternative for DMQ/RPW; preferred SMD is not claimed.
# Explicit +0.025 mm meets their <=0.05 mm all-around example; DBV +0.05
# meets <=0.07 mm. Existing square-corner copper remains unchanged.
for q in pads:q['soldermask_margin']=.05 if q['pcb_component_id']==pc['U_CARRIER_LIMIT']['pcb_component_id'] else .025
c=[q for q in c if not(q['type']=='pcb_solder_paste' and q.get('pcb_component_id') in ids)];added=[]
def rr(x,y,w,h):return box(x-w/2+.05,y-h/2+.05,x+w/2-.05,y+h/2-.05).buffer(.05,quad_segs=16)
def paste(name,pin,poly,index):
 comp=pc[name];xs,ys=comp['center']['x'],comp['center']['y'];mirror=-1 if comp['layer']=='bottom' else 1
 pad=next(q for q in pads if q['pcb_component_id']==comp['pcb_component_id'] and q['port_hints']==['pin'+str(pin)])
 added.append(dict(type='pcb_solder_paste',pcb_solder_paste_id='paste_reviewed_'+name+'_'+str(index),pcb_smtpad_id=pad['pcb_smtpad_id'],pcb_component_id=comp['pcb_component_id'],shape='polygon',layer=comp['layer'],points=[dict(x=xs+mirror*x,y=ys+y) for x,y in list(poly.exterior.coords)[:-1]]))
for name in ['U_CARRIER_LIMIT','U_CM4_3V3_PRECISE']:
 for i,q in enumerate(q for q in pads if q['pcb_component_id']==pc[name]['pcb_component_id']):
  dx=q['x']-pc[name]['center']['x'];dy=q['y']-pc[name]['center']['y'];dx=-dx if pc[name]['layer']=='bottom' else dx
  paste(name,int(q['port_hints'][0][3:]),rr(dx,dy,q['width'],q['height']),i)
name='U_AUX_EFUSE';index=0
for pin,x,y in [(2,-.9,.225),(3,-.9,-.225),(8,.9,-.225),(9,.9,.225)]:paste(name,pin,rr(x,y,.6,.25),index);index+=1
for pin,xsign,ysign in [(1,-1,1),(4,-1,-1),(7,1,-1),(10,1,1)]:
 x=xsign*.9;y=ysign*.6875;stemx=xsign*.7125;stemy=ysign*.875
 poly=unary_union([box(x-.3,y-.1375,x+.3,y+.1375),box(stemx-.1125,stemy-.325,stemx+.1125,stemy+.325)])
 poly=poly.buffer(-.05,quad_segs=16).buffer(.05,quad_segs=16)
 paste(name,pin,poly,index);index+=1
for pin,x in [(5,-.25),(6,.25)]:
 for y in [-.63,.63]:paste(name,pin,rr(x,y,.28,1.06),index);index+=1
assert len(added)==24;c.extend(added);a.output.write_text(json.dumps(c,separators=(',',':')));print(json.dumps(dict(inputSha256=hashlib.sha256(raw).hexdigest(),outputSha256=hashlib.sha256(a.output.read_bytes()).hexdigest(),changedPads=26,removedPaste=26,addedPaste=24,copperChanged=False,stencilThicknessContractMm={'U_AUX_EFUSE':.100,'U_CARRIER_LIMIT':.125,'U_CM4_3V3_PRECISE':.125},requiresStepStencilOrSeparateProcessQualification=True,manufacturingApproval=False)))
