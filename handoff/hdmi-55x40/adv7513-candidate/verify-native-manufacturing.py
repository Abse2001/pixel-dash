#!/usr/bin/env python3
"""Assert the IC manufacturing delta is isolated from all copper and placements."""
import argparse,gzip,json,hashlib,math
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('before',type=Path);p.add_argument('after',type=Path);a=p.parse_args();load=lambda p:json.loads(gzip.decompress(p.read_bytes()));b=load(a.before);r=load(a.after);ids={'pcb_component_adv_U_HDMI_ADV','pcb_component_adv_U_VIDEO_ISO'};paste=[q for q in r if q['type']=='pcb_solder_paste' and q.get('pcb_component_id') in ids];assert len(paste)==151
strip=lambda q:{k:v for k,v in q.items() if k!='soldermask_margin'};without=lambda r:[strip(q) for q in r if not(q['type']=='pcb_solder_paste' and q.get('pcb_component_id') in ids)];assert without(b)==without(r),'Unexpected copper/placement/other-record change'
pads={q['pcb_smtpad_id']:q for q in r if q['type']=='pcb_smtpad' and q.get('pcb_component_id') in ids};assert len(pads)==148
for q in paste:
 pad=pads[q['pcb_smtpad_id']];assert q['layer']==pad['layer']
 if pad['shape']=='circle':
  assert pad['soldermask_margin']==.05 and q['shape']=='polygon' and len(q['points'])==68 and not any(x in q for x in ['x','y','radius'])
  xs=[v['x'] for v in q['points']];ys=[v['y'] for v in q['points']];assert math.isclose(max(xs)-min(xs),.25,abs_tol=1e-12) and math.isclose(max(ys)-min(ys),.25,abs_tol=1e-12)
 else:assert pad['soldermask_margin']==(.05 if pad['width']==pad['height']==5.2 else .025)
assert sum(q['layer']=='top' for q in paste)==68 and sum(q['layer']=='bottom' for q in paste)==83
print(json.dumps(dict(copperPlacementAndOtherRecordsUnchanged=True,icPads=148,pasteRecords=151,avcRoundedSquarePolygons=83,passed=True,manufacturingApproval=False),indent=2))
