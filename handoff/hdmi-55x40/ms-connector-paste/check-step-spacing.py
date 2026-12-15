import gzip,json,math,pathlib,sys
from shapely.geometry import box,Point
from shapely.affinity import rotate
b=json.loads(gzip.decompress(pathlib.Path(sys.argv[1]).read_bytes()));names={x['source_component_id']:x['name']for x in b if x['type']=='source_component'};pcs={x['pcb_component_id']:names[x['source_component_id']]for x in b if x['type']=='pcb_component'}
def poly(x):
 if x['shape']=='circle':return Point(x['x'],x['y']).buffer(x['radius'])
 p=box(x['x']-x['width']/2,x['y']-x['height']/2,x['x']+x['width']/2,x['y']+x['height']/2)
 return rotate(p,x.get('ccw_rotation',0),origin=(x['x'],x['y']))
q=[x for x in b if x['type']=='pcb_solder_paste'];out={}
for ref in('J1','J2'):
 c=[poly(x)for x in q if pcs[x['pcb_component_id']]==ref];zone=box(min(v.bounds[0]for v in c),min(v.bounds[1]for v in c),max(v.bounds[2]for v in c),max(v.bounds[3]for v in c));neighbors=[]
 for x in q:
  if x['layer']!='bottom'or pcs[x['pcb_component_id']]in('J1','J2'):continue
  g=poly(x);neighbors.append({'id':x['pcb_solder_paste_id'],'reference':pcs[x['pcb_component_id']],'edgeDistanceToConnectorStepBoxMm':zone.distance(g),'shape':x['shape'],'x':x['x'],'y':x['y']})
 out[ref]={'connectorIncludingMechanicalAperturesBboxMm':list(zone.bounds),'nearestNonConnectorBottomApertures':sorted(neighbors,key=lambda x:x['edgeDistanceToConnectorStepBoxMm'])[:12]}
print(json.dumps(out,indent=2))
