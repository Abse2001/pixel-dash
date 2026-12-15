#!/usr/bin/env python3
"""Reviewed IC-only mask/paste increment; copper and placement are immutable."""
import argparse,copy,gzip,hashlib,importlib.util,json,math
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('native',type=Path);p.add_argument('output',type=Path);p.add_argument('--base-native',type=Path,default=Path('/workspace/hdmi-exact/restored/layout-zero-clearance.circuit.json'));a=p.parse_args();raw=gzip.decompress(a.native.read_bytes());sha=lambda x:hashlib.sha256(x).hexdigest();assert sha(raw)=='a88455da85cf89ce6e508559c1e20568b0846301faea03e5669ee7d0079a3f17';r=json.loads(raw);before=copy.deepcopy(r);ids={'pcb_component_adv_U_HDMI_ADV','pcb_component_adv_U_VIDEO_ISO'};pads=[q for q in r if q['type']=='pcb_smtpad' and q['pcb_component_id'] in ids];assert len(pads)==148;assert not any(q['type']=='pcb_solder_paste' and q.get('pcb_component_id') in ids for q in r);added=[]
for q in pads:
 ep=q['shape']=='rect' and q['width']==q['height']==5.2
 q['soldermask_margin']=.05 if q['shape']=='circle' or ep else .025
 base=dict(type='pcb_solder_paste',layer=q['layer'],pcb_component_id=q['pcb_component_id'],pcb_smtpad_id=q['pcb_smtpad_id'],subcircuit_id=q['subcircuit_id'])
 if q['shape']=='circle':
  points=[]
  for dx,dy,degrees in [(.075,.075,0),(-.075,.075,90),(-.075,-.075,180),(.075,-.075,270)]:
   for i in range(17):
    angle=math.radians(degrees+i*90/16);points.append(dict(x=q['x']+dx+.05*math.cos(angle),y=q['y']+dy+.05*math.sin(angle)))
  added.append(dict(base,pcb_solder_paste_id='paste_'+q['pcb_smtpad_id'],shape='polygon',points=points))
 elif ep:
  for i,(dx,dy) in enumerate([(-1.2,-1.2),(-1.2,1.2),(1.2,-1.2),(1.2,1.2)]):added.append(dict(base,pcb_solder_paste_id='paste_'+q['pcb_smtpad_id']+'_'+str(i),shape='rect',width=2.,height=2.,x=q['x']+dx,y=q['y']+dy))
 else:added.append(dict(base,pcb_solder_paste_id='paste_'+q['pcb_smtpad_id'],shape='rect',width=q['width'],height=q['height'],x=q['x'],y=q['y']))
r.extend(added);strip=lambda q:{k:v for k,v in q.items() if k!='soldermask_margin'};assert [strip(q) for q in r if q['type']!='pcb_solder_paste']==[strip(q) for q in before if q['type']!='pcb_solder_paste'];assert len(added)==151
a.output.mkdir(exist_ok=False,parents=True);b=json.dumps(r,separators=(',',':')).encode();(a.output/'native-floorplan.circuit.json.gz').write_bytes(gzip.compress(b,mtime=0));here=Path(__file__).resolve().parent;spec=importlib.util.spec_from_file_location('delta',here.parent/'compact-circuit-delta.py');d=importlib.util.module_from_spec(spec);spec.loader.exec_module(d);base=a.base_native.read_bytes();patch=d.create(base,b);assert d.restore(base,patch)==b;(a.output/'candidate.delta.json.gz').write_bytes(gzip.compress(d.encode(patch),mtime=0));receipt=dict(inputSha256=sha(raw),candidateSha256=sha(b),modifiedSmtPads=148,newPasteRecords=151,frontPaste=68,backPaste=83,avcPasteShape="0.25mm rounded square R0.05,68point polygon",avcStencilReferenceMm=.125,arcInwardErrorMaxMm=.0000603,epPasteCoverage=16/5.2**2,copperAndPlacementUnchanged=True,scope='IC-only NSMD mask and engineering stencil windows, preserving incomplete A884 copper; full-board CAM/body/stencil qualification remains open',manufacturingHold=True);(a.output/'manufacturing-fields-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
