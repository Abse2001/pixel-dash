#!/usr/bin/env python3
"""Independent material/barrel readback of fixed EP deck; no solver."""
import argparse,gzip,json,hashlib,pathlib,xml.etree.ElementTree as E
from shapely.geometry import Polygon,Point
from shapely.ops import unary_union
p=argparse.ArgumentParser();p.add_argument('deck',type=pathlib.Path);p.add_argument('native',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args();sha=lambda b:hashlib.sha256(b).hexdigest();nr=gzip.decompress(a.native.read_bytes());assert sha(nr)=='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6';n=json.loads(nr);board=next(q for q in n if q['type']=='pcb_board');outline=Polygon([(v['x'],v['y']) for v in board['outline']]);vias=[q for q in n if q['type']=='pcb_via'];holes=[q for q in n if q['type']=='pcb_hole'];wanted={}
with gzip.open(a.deck,'rb') as f:
 for ev,q in E.iterparse(f,events=['end']):
  name=q.get('Name','')
  if q.find('Primitives') is not None:
   if name.startswith(('dielectric_','NPTH_air_','copper_layer_background_')) or name=='via_barrels_engineering_wall':wanted[name]=E.fromstring(E.tostring(q))
   q.clear()
zc=[.4987,.3742,.109,-.109,-.3742,-.4987];th=[.035,.0152,.0152,.0152,.0152,.035];eps=[4.1,4.23,4.4,4.23,4.1]
def poly(q):return Polygon([(float(v.get('X1')),float(v.get('X2'))) for v in q.findall('Vertex')])
for j in range(5):
 q=wanted['dielectric_'+str(j)];prop=q.find('Property');assert float(prop.get('Epsilon'))==eps[j] and float(prop.get('Kappa'))==0;v=q.find('Primitives/LinPoly');assert poly(v).symmetric_difference(outline).area<1e-12;lo=zc[j+1]+th[j+1]/2;hi=zc[j]-th[j]/2;assert abs(float(v.get('Elevation'))-lo)<1e-12 and abs(float(v.get('Length'))-(hi-lo))<1e-12
for j in range(6):
 q=wanted['copper_layer_background_'+str(j)];assert float(q.find('Property').get('Epsilon'))==(1 if j in [0,5] else eps[min(j,4)]);v=q.find('Primitives/LinPoly');assert poly(v).symmetric_difference(outline).area<1e-12;assert abs(float(v.get('Elevation'))-(zc[j]-th[j]/2))<1e-12 and abs(float(v.get('Length'))-th[j])<1e-12
assert len(holes)==4
for j,h in enumerate(holes):
 q=wanted['NPTH_air_'+str(j)];assert float(q.find('Property').get('Epsilon'))==1;cy=q.find('Primitives/Cylinder');assert float(cy.get('Radius'))==h.get('hole_diameter',h.get('diameter'))/2
 for tag,z in [('P1',-.5162),('P2',.5162)]:assert [float(cy.find(tag).get(k)) for k in 'XYZ']==[h['x'],h['y'],z]
barrel=wanted['via_barrels_engineering_wall'];assert barrel.tag=='Metal';actual=[]
for v in barrel.find('Primitives'):
 assert v.tag=='LinPoly' and float(v.get('Elevation'))==-.5162 and float(v.get('Length'))==1.0324;actual.append(poly(v))
expected=[Point(v['x'],v['y']).buffer(v['hole_diameter']/2+.025,quad_segs=16).difference(Point(v['x'],v['y']).buffer(v['hole_diameter']/2,quad_segs=16)) for v in vias];delta=unary_union(expected).symmetric_difference(unary_union(actual)).area;assert delta<1e-9
r={'checkerSha256':sha(pathlib.Path(__file__).read_bytes()),'nativeSha256':sha(nr),'fiveDielectricLayersExactNominalEpsilonAndZ':True,'dielectricKappaZero':True,'sixLayerBackgroundsVerified':True,'fourNpthAirBoresVerified':True,'barrelModel':'PEC 0.025mm engineering wall; quad16 faceting, not plated-thickness guarantee','nativeViaCount':len(vias),'barrelSerializedPolygons':len(actual),'barrelUnionDifferenceMm2':delta,'physicalQualification':False};a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
