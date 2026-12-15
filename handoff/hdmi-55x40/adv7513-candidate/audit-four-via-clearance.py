#!/usr/bin/env python3
import gzip,json,sys
from pathlib import Path
from shapely.geometry import Point
from via_diagnostic_geometry import model,SHA
f=Path(sys.argv[1]);r=gzip.decompress(f.read_bytes());rows=json.loads(r);obs,holes=model(rows);find=[];mins=[]
for vid in ['m_via_813','m_via_817','m_via_870','m_via_935']:
 v=next(q for q in rows if q.get('pcb_via_id')==vid);p=Point(v['x'],v['y']);vv=[]
 for o in obs:
  if o['id']==vid:continue
  req=.2 if o['kind']=='pad' else .1
  if o['kind']=='pad':gap=p.distance(o['core'])-o['radius']-.075
  elif o['net']!=v['net_name']:gap=p.distance(o['core'])-o['radius']-.125
  else:continue
  vv.append((gap-req,o['id'],o['kind'],o['layer'],gap,req))
  if gap<req-1e-8:find.append(dict(via=vid,other=o['id'],kind=o['kind'],layer=o['layer'],gapMm=gap,minimumMm=req))
 for h in holes:
  if h['id']==vid:continue
  gap=p.distance(h['center'])-.075-h['radius'];vv.append((gap-.2,h['id'],'bore',None,gap,.2))
  if gap<.2-1e-8:find.append(dict(via=vid,other=h['id'],kind='bore',gapMm=gap,minimumMm=.2))
 mins.append(dict(via=vid,limiting=sorted(vv,key=lambda z:z[0])[:5]))
report=dict(nativeSha256=SHA(r),scope='Selected four via nominal bore-to-pad .2, bore-to-bore .2, foreign land-to-copper .1; every object/layer checked without same-net pad exemption',findings=find,limitingWitnesses=mins,passed=not find,fullBoardDrcPassed=False);Path(sys.argv[2]).write_text(json.dumps(report,indent=2)+'\n');print('selected via findings',len(find))
