from pathlib import Path
import json,gzip,hashlib,math,collections
import shapely
from shapely.geometry import Point,box,LineString
from shapely.affinity import rotate,translate
from shapely.strtree import STRtree
raw=gzip.decompress(Path('/workspace/hdmi-adv-aux300-clean-semantic-v1/native-floorplan.circuit.json.gz').read_bytes());assert hashlib.sha256(raw).hexdigest()=='14583095480c2639de6f678cf3bc1aab8a3b67183b62e164e8431db153205516';c=json.loads(raw);sc={q['source_component_id']:q['name'] for q in c if q['type']=='source_component'};pc={q['pcb_component_id']:q for q in c if q['type']=='pcb_component'};names={k:sc[q['source_component_id']] for k,q in pc.items()};adv=next(q for q in pc.values() if names[q['pcb_component_id']]=='U_HDMI_ADV');pid=adv['pcb_component_id'];oldcenter=adv['center'];ignored={'U_HDMI_ADV','U_CARRIER_I2C'};meta=[];geoms=[];moving=[]
def shape(q):
 x,y=q['x'],q['y'];s=q['shape']
 if s=='circle':return Point(x,y).buffer(q['radius'],quad_segs=64)
 if s in ['rect','rotated_rect']:return rotate(box(x-q['width']/2,y-q['height']/2,x+q['width']/2,y+q['height']/2),q.get('ccw_rotation',0),origin=(x,y))
 if s=='rotated_pill':
  r=min(q['width'],q['height'])/2;d=abs(q['width']-q['height'])/2;g=Point(x,y) if d==0 else LineString([(x-d,y),(x+d,y)]) if q['width']>=q['height'] else LineString([(x,y-d),(x,y+d)]);return rotate(g.buffer(r,quad_segs=64),q.get('ccw_rotation',0),origin=(x,y))
 raise ValueError(s)
for q in c:
 if q['type']!='pcb_smtpad':continue
 if q['pcb_component_id']==pid:moving.append(shape(q));continue
 if q['layer']!='top' or names[q['pcb_component_id']] in ignored:continue
 geoms.append(shape(q));meta.append(dict(id=q['pcb_smtpad_id'],ref=names[q['pcb_component_id']]))
tree=STRtree(geoms);holes=[q for q in c if q['type']=='pcb_hole'];bodies=[]
for cid,q in pc.items():
 if q['layer']!='top' or names[cid] in ignored:continue
 x,y=q['center']['x'],q['center']['y'];bodies.append((names[cid],box(x-q['width']/2,y-q['height']/2,x+q['width']/2,y+q['height']/2)))
rows=[]
for xi in range(175,213):
 for yi in range(-110,-69):
  x,y=xi/10,yi/10;dx=x-oldcenter['x'];dy=y-oldcenter['y'];find=[];mindrill=100.;mingap=100.
  for j,g0 in enumerate(moving):
   g=translate(g0,dx,dy)
   for i in tree.query(g.buffer(.15)):
    distance=g.distance(geoms[i]);mingap=min(mingap,distance)
    if distance<.15-1e-9:find.append(dict(kind='pad',movingPad=j,fixed=meta[i],distanceMm=distance))
   for hole in holes:
    d=g.distance(Point(hole['x'],hole['y']))-hole['hole_diameter']/2;mindrill=min(mindrill,d)
    if d<.2-1e-9:find.append(dict(kind='npth',movingPad=j,id=hole['pcb_hole_id'],distanceMm=d))
   if not box(-27.3,-19.8,27.3,19.8).covers(g):find.append(dict(kind='edge',movingPad=j))
  body=box(x-5.1,y-5.1,x+5.1,y+5.1);bodyconf=[]
  for name,g in bodies:
   if body.distance(g)<.1-1e-9:bodyconf.append(name)
  for h in holes:
   if body.distance(Point(h['x'],h['y']))<h['hole_diameter']/2+.5-1e-9:bodyconf.append(h['pcb_hole_id'])
  rows.append(dict(centerMm=[x,y],padAndEdgeFindings=len(find),conservativeBodyEnvelopeFindings=bodyconf,minimumNpthCopperGapMm=mindrill,findings=find))
feasible=[q for q in rows if q['padAndEdgeFindings']==0];allclear=[q for q in feasible if not q['conservativeBodyEnvelopeFindings']];rows.sort(key=lambda q:(sum(f['kind'] in ['npth','edge'] for f in q['findings'])+sum(n.startswith('pcb_hole_') for n in q['conservativeBodyEnvelopeFindings']),len({f['fixed']['ref'] for f in q['findings'] if f['kind']=='pad'}|{n for n in q['conservativeBodyEnvelopeFindings'] if not n.startswith('pcb_hole_')}),q['padAndEdgeFindings'],math.dist(q['centerMm'],[20,-8])))
r=dict(nativeSha256=hashlib.sha256(raw).hexdigest(),searchScriptSha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),centersChecked=len(rows),checkedTopPads=len(geoms),movingAdvPads=len(moving),deliberatelyMovingRefs=sorted(ignored),allOtherSourcePadsRetained=True,spacingRequirementMm=.15,npthCopperRequirementMm=.2,bodyGapScreenMm=.1,bodyHoleKeepoutExtraMm=.5,padFeasibleCenters=len(feasible),conservativeBodyFeasibleCenters=len(allclear),feasibleExamples=allclear[:30],bestCandidates=rows[:15],limitations=['Read-only placement opportunity, no global copper reroute or native modification','Body screen uses retained native component bounds, not newly asserted manufacturer dimensions','All existing traces/pours/vias, components on opposite side, new passive placement, electrical and common revision DRC still need checks','Circle-distance polygons are broad numeric exploratory approximations; production analytic DFM must decide final clearance'],manufacturingApproval=False)
Path('/workspace/hdmi-adv-placement-review/search-right-relocation.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k not in ['feasibleExamples','bestCandidates','limitations']},indent=2));print(json.dumps([dict(centerMm=q['centerMm'],padAndEdgeFindings=q['padAndEdgeFindings'],conservativeBodyEnvelopeFindings=q['conservativeBodyEnvelopeFindings'],relocationRefs=sorted({f['fixed']['ref'] for f in q['findings'] if f['kind']=='pad'}|{n for n in q['conservativeBodyEnvelopeFindings'] if not n.startswith('pcb_hole_')})) for q in rows[:3]],indent=2))
