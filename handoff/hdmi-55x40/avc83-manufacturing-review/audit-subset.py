#!/usr/bin/env python3
"""Primary83-ball handedness/source mapping on an isolated actual package subset."""
import argparse,json,math,hashlib
from pathlib import Path
from shapely.geometry import Polygon,box
p=argparse.ArgumentParser();p.add_argument('version',choices=['v49','v46']);p.add_argument('input',type=Path);p.add_argument('output',type=Path);a=p.parse_args();raw=a.input.read_bytes();n=json.loads(raw);rows='ABCDEFGHJKLMNP';balls=[r+str(c)for r in rows for c in range(1,7)if r+str(c)!='G3'];side='bottom'if a.version=='v49'else'top';cx,cy=(-17.6,-13.5)if side=='bottom'else(-16.,-15.5);rotation=0 if side=='bottom'else 90;fail=[];checked=0;src=[q for q in n if q['type']=='source_component'];pc=[q for q in n if q['type']=='pcb_component'];sp=[q for q in n if q['type']=='source_port'];pp=[q for q in n if q['type']=='pcb_port'];pads=[q for q in n if q['type']=='pcb_smtpad'];paste=[q for q in n if q['type']=='pcb_solder_paste'];valid=len(src)==len(pc)==1 and len(sp)==len(pp)==len(pads)==len(paste)==83 and {q['name']for q in sp}==set(balls)and {q['pin_number']for q in sp}==set(range(1,84))
if not valid:fail.append('Exactly83 source balls/ports/Cu/paste required; G3 absent')
else:
 if src[0]['manufacturer_part_number']!='SN74AVC24T245NMUR':fail.append('Exact NMU order required')
 if pc[0]['center']!={'x':cx,'y':cy}or pc[0]['rotation']!=rotation or pc[0]['layer']!=side:fail.append('Package projection identity')
 for index,ball in enumerate(balls,1):
  source=next(q for q in sp if q['name']==ball);port=next(q for q in pp if q['source_port_id']==source['source_port_id']);pad=next(q for q in pads if q['pcb_port_id']==port['pcb_port_id']);pt=next(q for q in paste if q['pcb_smtpad_id']==pad['pcb_smtpad_id']);x=(int(ball[1:])-3.5)*.65;y=(6.5-rows.index(ball[0]))*.65
  if side=='bottom':x=-x
  t=math.radians(rotation);x,y=cx+x*math.cos(t)-y*math.sin(t),cy+x*math.sin(t)+y*math.cos(t);checked+=12
  if source['pin_number']!=index or source['source_port_id']!='source_port_adv_U_VIDEO_ISO_'+ball:fail.append(ball+' software index/ball identity mismatch')
  if math.dist((x,y),(pad['x'],pad['y']))>1e-10 or math.dist((x,y),(port['x'],port['y']))>1e-10 or port['layers']!=[side]:fail.append(ball+' primary grid/mirror/rotation')
  if pad['shape']!='circle'or pad['radius']!=.125 or pad.get('soldermask_margin')!=.05 or pad['layer']!=side:fail.append(ball+' unchanged circle Cu/explicit mask reference')
  if pt['shape']!='polygon'or pt['layer']!=side or len(pt.get('points',[]))!=68:fail.append(ball+' manufacturer rounded-square paste')
  else:
   g=Polygon([(v['x'],v['y'])for v in pt['points']]);target=box(x-.075,y-.075,x+.075,y+.075).buffer(.05,quad_segs=256)
   if not g.is_valid or g.symmetric_difference(target).area>2e-5:fail.append(ball+' paste dimensions/R.05')
out=dict(version=a.version,inputSha256=hashlib.sha256(raw).hexdigest(),checkerSha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),passed=not fail,failures=fail,individualPrimarySourceGeometryChecks=checked,ballCount=83,missingBall='G3',factoryCplAndPin1AngleApproved=False,noNativeWritten=True,manufacturingApproval=False);a.output.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(dict(version=a.version,passed=not fail,checks=checked,failures=fail[:4])));raise SystemExit(bool(fail))
