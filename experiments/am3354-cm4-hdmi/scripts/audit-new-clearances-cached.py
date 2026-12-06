"""Independent exact physical clearances of new candidate routes; read only."""
import json,sys,hashlib
from pathlib import Path
from shapely.geometry import Point,LineString,box
from shapely.ops import unary_union
D=Path('/workspace/cm4-hdmi-preserved');M=D/'models'/sys.argv[1];ts=json.loads(Path(sys.argv[2]).read_text());before_sha=hashlib.sha256((M/'dist/module.circuit.json').read_bytes()).hexdigest();ns={'__file__':str(M/'check-locked-routing-feasibility.py')};exec(compile(Path(ns['__file__']).read_text().split('results=[];nets=')[0],ns['__file__'],'exec'),ns)
fields=[]
for name in ['U1','U_DDR']:
 ps=[p for p in ns['pads'] if p['ref'].startswith(name+'.')];fields.append(box(min(p['x'] for p in ps)-.35,min(p['y'] for p in ps)-.35,max(p['x'] for p in ps)+.35,max(p['y'] for p in ps)+.35))
ballField=unary_union(fields)
issues=[];metrics=[];L=['top','inner1','inner2','inner3','inner4','bottom'];foreign={}
for t in ts:
 n=t['source_trace_id']
 if n not in foreign:foreign[n]={l:unary_union([g for (ly,net),g in ns['metal'].items() if ly==l and net!=n]) for l in L}
 length=0;minimum=1e10
 for i,(a,b) in enumerate(zip(t['route'],t['route'][1:])):
  if a['route_type']!=b['route_type'] or a['route_type']!='wire' or a['layer']!=b['layer']:continue
  line=LineString([(a['x'],a['y']),(b['x'],b['y'])]);
  if a['width']<.09-1e-8 or (a['width']<.1-1e-8 and not ballField.covers(line)):issues.append(dict(net=n,kind='unsupported-width-or-outside-BGA-field',segment=i,widthMm=a['width'],a=a,b=b))
  length+=line.length;gap=line.distance(foreign[n][a['layer']])-a['width']/2;minimum=min(minimum,gap)
  if gap<.1-1e-6:issues.append(dict(net=n,kind='wire-clearance',layer=a['layer'],segment=i,gapMm=gap,a=a,b=b))
 for p in t['route']:
  if p['route_type']!='via':continue
  for l in L:
   gap=Point(p['x'],p['y']).distance(foreign[n][l])-p['via_diameter']/2;minimum=min(minimum,gap)
   if gap<.1-1e-6:issues.append(dict(net=n,kind='via-annulus-clearance',layer=l,gapMm=gap,point=p))
   holeGap=Point(p['x'],p['y']).distance(foreign[n][l])-p['via_hole_diameter']/2
   if holeGap<.2-1e-6:issues.append(dict(net=n,kind='drill-wall-to-foreign-copper',layer=l,gapMm=holeGap,point=p))
  for v in ns['vias']:
   dx,dy=v['x']-p['x'],v['y']-p['y'];distance=(dx*dx+dy*dy)**.5
   if distance<1e-7:continue
   wall=distance-(v.get('hole',v.get('hole_diameter',.1))+p['via_hole_diameter'])/2
   if wall<.3-1e-6:issues.append(dict(net=n,kind='drill-wall-spacing',wallMm=wall,point=p,other=v))
 metrics.append(dict(net=n,lengthMm=length,minimumPhysicalForeignCopperGapMm=minimum))
r=dict(pass_=not issues,issueCount=len(issues),issues=issues,metrics=metrics,scope='Read-only exact physical 0.1 mm wire/pad/pour clearance and 0.3 mm drill-wall spacing, 0.2 mm drill-wall-to-foreign-Cu, and 0.09 mm BGA-only widths of selected new routes. No electrical SI, impedance, timing, mechanical or manufacturing sign-off.')
assert hashlib.sha256((M/'dist/module.circuit.json').read_bytes()).hexdigest()==before_sha,'Circuit changed during audit'
r['circuitSha256']=before_sha
(M/'dist/cached-new-route-clearances.json').write_text(json.dumps(r,indent=2));print(json.dumps(dict(pass_=r['pass_'],issueCount=len(issues),firstIssues=issues[:4],metrics=metrics)))
