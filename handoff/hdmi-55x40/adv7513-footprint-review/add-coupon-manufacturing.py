#!/usr/bin/env python3
"""Engineering mask/paste coupon change only; preserves all copper. Full native/CAM/stencil qualification remains open."""
import argparse,json,hashlib,math
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('input',type=Path);p.add_argument('output',type=Path);a=p.parse_args();assert hashlib.sha256(a.input.read_bytes()).hexdigest()=='7f66bf41d225eef98837b4a3117d0a8067b329f8f1c849b3e086a83f61f8360f','Unreviewed coupon input';c=json.loads(a.input.read_bytes());assert sum(x['type']=='pcb_smtpad' for x in c)==148 and not any(x['type']=='pcb_solder_paste' for x in c);added=[]
for q in list(c):
 if q['type']!='pcb_smtpad':continue
 q['soldermask_margin']=.05 if q['shape']=='circle' or q['width']==q['height']==5.2 else .025
 base={'type':'pcb_solder_paste','layer':q['layer'],'pcb_component_id':q['pcb_component_id'],'pcb_smtpad_id':q['pcb_smtpad_id'],'subcircuit_id':q['subcircuit_id']}
 if q['shape']=='circle':
  points=[]
  for dx,dy,degrees in [(.075,.075,0),(-.075,.075,90),(-.075,-.075,180),(.075,-.075,270)]:
   for i in range(17):
    angle=math.radians(degrees+i*90/16);points.append({'x':q['x']+dx+.05*math.cos(angle),'y':q['y']+dy+.05*math.sin(angle)})
  added.append(dict(base,pcb_solder_paste_id='paste_'+q['pcb_smtpad_id'],shape='polygon',points=points))
 elif q['width']==q['height']==5.2:
  for i,(dx,dy) in enumerate([(-1.2,-1.2),(-1.2,1.2),(1.2,-1.2),(1.2,1.2)]):added.append(dict(base,pcb_solder_paste_id='paste_'+q['pcb_smtpad_id']+'_'+str(i),shape='rect',width=2.,height=2.,x=q['x']+dx,y=q['y']+dy))
 else:added.append(dict(base,pcb_solder_paste_id='paste_'+q['pcb_smtpad_id'],shape='rect',width=q['width'],height=q['height'],x=q['x'],y=q['y']))
c.extend(added);a.output.write_text(json.dumps(c,separators=(',',':')));print(json.dumps({'inputSha256':hashlib.sha256(a.input.read_bytes()).hexdigest(),'outputSha256':hashlib.sha256(a.output.read_bytes()).hexdigest(),'addedPasteRecords':len(added),'epAreaCoverage':16/(5.2**2),'manufacturingApproval':False}))
