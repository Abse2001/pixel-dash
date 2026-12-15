#!/usr/bin/env python3
import gzip,json,sys
from pathlib import Path
from shapely.geometry import Point
from via_diagnostic_geometry import SHA,model,protection,assert_exterior
f=Path(sys.argv[1]);out=Path(sys.argv[2]);raw=gzip.decompress(f.read_bytes());r=json.loads(raw);objects,holes=model(r);vi={q['pcb_via_id']:q for q in r if q['type']=='pcb_via'};routes=[q for q in r if q['type']=='pcb_trace' and q['pcb_trace_id'].startswith('pcb_trace_adv_avc_ground_')];regions=protection(r,'/workspace/hdmi-adv-bulk1v8-bottom-v50/connectivity-r4/plan.json');find=[];reports=[]
for t in routes:
 ident=t['pcb_trace_id'];segs=[o for o in objects if o['id']==ident];local=[];joined=set();mincu=1e99;minhole=1e99
 endpoints=[Point(t['route'][i]['x'],t['route'][i]['y']) for i in [0,-1]];terminalViaIds={k for k,v in vi.items() if v['net_name']==t['net_name'] and any(p.distance(Point(v['x'],v['y']))<=v['outer_diameter']/2+t['route'][0]['width']/2+1e-8 for p in endpoints)}
 for s in segs:
  assert_exterior(s['geometry'],regions)
  for o in objects:
   if o['layer']!=s['layer'] or o['net']==s['net']:continue
   gap=s['core'].distance(o['core'])-s['radius']-o['radius'];mincu=min(mincu,gap)
   if gap<.1-1e-8:local.append(dict(kind='foreign-copper',segment=s['segment'],other=o['id'],gapMm=gap))
  for h in holes:
   gap=s['core'].distance(h['center'])-s['radius']-h['radius'];v=vi.get(h['id'])
   # Trace endpoint joined to a same-net via annulus is a terminal for its entire lead-in; a mid-route pass-by is never exempted.
   if h['id'] in terminalViaIds:joined.add(h['id']);continue
   minhole=min(minhole,gap)
   if gap<.2-1e-8:local.append(dict(kind='nonterminal-hole',segment=s['segment'],other=h['id'],gapMm=gap))
 find += [dict(route=ident,**q) for q in local];reports.append(dict(route=ident,net=t['net_name'],layer=segs[0]['layer'],minimumForeignCopperGapMm=mincu,minimumNonterminalBoreGapMm=minhole,explicitSameNetViaTerminalIds=sorted(joined),findings=local,all438RegionSupportsExterior=True))
report=dict(nativeSha256=SHA(raw),producerSha256=SHA(Path(__file__).read_bytes()),geometryHelperSha256=SHA((Path(__file__).parent/'via_diagnostic_geometry.py').read_bytes()),routeCount=len(routes),routes=reports,findings=find,passed=not find,existingDrcOrManufacturingPassed=False);out.write_text(json.dumps(report,indent=2)+'\n');print('AVC ground routes',len(routes),'findings',len(find))
