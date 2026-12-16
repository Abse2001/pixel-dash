"""Small 2D electrostatic screen, no FDTD, no board modification. Other nets omitted (not silently grounded)."""
import pathlib,json,gzip,hashlib,math,collections,sys,time
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
from shapely.geometry import Polygon,Point,LineString
from shapely.ops import unary_union
raw=gzip.decompress(pathlib.Path('/workspace/hdmi-ms-connector-paste-v1/candidate.circuit.json.gz').read_bytes());d=json.loads(raw)
assert hashlib.sha256(raw).hexdigest()=='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6'
lys=['top','inner1','inner2','inner3','inner4','bottom'];zc=[.4987,.3742,.109,-.109,-.3742,-.4987];th=[.035,.0152,.0152,.0152,.0152,.035]
cu=collections.defaultdict(list);traces=collections.defaultdict(list)
for r in d:
 if r['type']=='pcb_copper_pour' and r['net_name']=='GND':
  b=r['brep_shape'];g=Polygon([(p['x'],p['y']) for p in b['outer_ring']['vertices']], [[(p['x'],p['y']) for p in v['vertices']] for v in b['inner_rings']]);
  if g.area:cu[r['layer']].append(g)
 if r['type']=='pcb_trace':
  for a,b in zip(r['route'],r['route'][1:]):
   if a['route_type']==b['route_type']=='wire' and a['layer']==b['layer'] and (a['x'],a['y'])!=(b['x'],b['y']):
    line=LineString([(a['x'],a['y']),(b['x'],b['y'])]);poly=line.buffer(a['width']/2)
    if r.get('net_name')=='GND':cu[a['layer']].append(poly)
    if r.get('net_name','').startswith('HDMI0_'):traces[r['net_name']].append((line,a['layer'],a['width'],r['pcb_trace_id'],poly))
cu={ly:unary_union(cu[ly]) for ly in lys}
board=Polygon([(p['x'],p['y']) for p in next(v for v in d if v['type']=='pcb_board')['outline']])
def intervals(g,origin,norm,span):
 cut=LineString([origin-span*norm,origin+span*norm]);v=g.intersection(cut);parts=list(v.geoms) if hasattr(v,'geoms') else [v];out=[]
 for part in parts:
  if part.geom_type=='LineString' and part.length>1e-9:
   q=[float(np.dot(np.asarray(p)-origin,norm)) for p in part.coords];out.append([min(q),max(q)])
 return out

def solve(case,h,span=2.):
 nx=round(2*span/h);nz=round(1.7/h);x=np.linspace(-span+h/2,span-h/2,nx);z=np.linspace(-.85+h/2,.85-h/2,nz);dx=x[1]-x[0];dz=z[1]-z[0];X,Z=np.meshgrid(x,z);label=np.zeros(X.shape,dtype=np.int8)
 label[[0,-1],:]=3;label[:,[0,-1]]=3
 for ly,zz,tt in zip(lys,zc,th):
  zzmask=np.abs(Z-zz)<=tt/2
  for lo,hi in case['groundIntervalsMm'][ly]:label[zzmask & (X>=lo)&(X<=hi)]=3
 for lab,key in [(1,'pIntervalMm'),(2,'nIntervalMm')]:
  lo,hi=case[key];mask=(np.abs(Z-case['zMm'])<=.0152/2)&(X>=lo)&(X<=hi);assert mask.sum()>0 and not np.any(label[mask]==3);label[mask]=lab
 bmask=np.array([board.covers(Point(*(np.array(case['originMm'])+xx*np.array(case['normalXy'])))) for xx in x]);er=np.ones(X.shape)
 # Nominal stack, including copper-adjacent dielectric fill used only outside conductors.
 for j in range(5):
  top=zc[j]-th[j]/2;bot=zc[j+1]+th[j+1]/2;mask=(Z<=top)&(Z>=bot)&bmask[None,:];er[mask]=[4.1,4.23,4.4,4.23,4.1][j]
 # Thin former copper layers outside metal filled with mean adjacent dielectric, avoids artificial air slits.
 for j in range(6):
  mask=(np.abs(Z-zc[j])<=th[j]/2)&bmask[None,:];er[mask]=[4.1,4.165,4.315,4.315,4.165,4.1][j]
 def cap(e):
  ids=np.full(label.shape,-1,dtype=int);unknown=label==0;ids[unknown]=np.arange(unknown.sum());fixed=np.zeros(label.shape);fixed[label==1]=.5;fixed[label==2]=-.5
  rows=[];cols=[];vals=[];rhs=np.zeros(unknown.sum());diag=np.zeros_like(rhs)
  for dy,ddx in [(1,0),(-1,0),(0,1),(0,-1)]:
   src=(slice(max(0,-dy),min(nz,nz-dy)),slice(max(0,-ddx),min(nx,nx-ddx)));dst=(slice(max(0,dy),min(nz,nz+dy)),slice(max(0,ddx),min(nx,nx+ddx)));ss=ids[src];tt=ids[dst];ok=ss>=0;g=(2*e[src]*e[dst]/(e[src]+e[dst]))*(dx/dz if dy else dz/dx);s=ss[ok];t=tt[ok];gg=g[ok];diag[s]+=gg;uu=t>=0;rows.extend(s[uu]);cols.extend(t[uu]);vals.extend(-gg[uu]);rhs[s[~uu]]+=gg[~uu]*fixed[dst][ok][~uu]
  rows.extend(np.arange(len(diag)));cols.extend(np.arange(len(diag)));vals.extend(diag);a=coo_matrix((vals,(rows,cols)),shape=(len(diag),len(diag))).tocsr();V=fixed.copy();V[unknown]=spsolve(a,rhs)
  charges=[]
  for lab in [1,2]:
   Q=0.
   for dy,ddx in [(1,0),(-1,0),(0,1),(0,-1)]:
    src=(slice(max(0,-dy),min(nz,nz-dy)),slice(max(0,-ddx),min(nx,nx-ddx)));dst=(slice(max(0,dy),min(nz,nz+dy)),slice(max(0,ddx),min(nx,nx+ddx)));m=(label[src]==lab)&(label[dst]!=lab);g=2*e[src]*e[dst]/(e[src]+e[dst])*(dx/dz if dy else dz/dx);Q+=float(np.sum(g[m]*(V[src][m]-V[dst][m])))
   charges.append(Q*8.8541878128e-12)
  return (charges[0]-charges[1])/2
 C=cap(er);C0=cap(np.ones_like(er));return {'stepMm':h,'nodes':nx*nz,'CdiffPfPerM':C*1e12,'CvacPfPerM':C0*1e12,'ZdiffOhm':1/(299792458*math.sqrt(C*C0)),'delayPsPerMm':math.sqrt(C/C0)/299792458*1e9,'model':'Actual slice GND pours+GND traces only; other nets omitted, finite groundedfarbox, no pad/via/launch/longitudinal changes or receiver. Nominal dielectric; not controlled-impedance certification.'}
rows=[]
for lane in ['TX0','TX1','TX2','CLK']:
 p=max(traces['HDMI0_'+lane+'_P'],key=lambda s:s[0].length);origin=np.array(p[0].interpolate(.5,normalized=True).coords[0]);aa,bb=np.array(p[0].coords[0]),np.array(p[0].coords[-1]);tan=(bb-aa)/np.linalg.norm(bb-aa);normal=np.array([-tan[1],tan[0]]);N=unary_union([v[4] for v in traces['HDMI0_'+lane+'_N'] if v[1]==p[1]]);nn=intervals(N,origin,normal,2.);assert nn;nn=min(nn,key=lambda q:abs(sum(q)/2));case={'lane':lane,'originMm':origin.tolist(),'normalXy':normal.tolist(),'signalLayer':p[1],'zMm':zc[lys.index(p[1])],'nativeLongestPTraceId':p[3],'pIntervalMm':[-p[2]/2,p[2]/2],'nIntervalMm':nn,'groundIntervalsMm':{ly:intervals(cu[ly],origin,normal,2.) for ly in lys}}
 case['solves']=[solve(case,h) for h in [.01,.005]];rows.append(case);print(lane,case['solves'],flush=True)
pathlib.Path('/workspace/hdmi-order-readiness/si-final/cross-sections.json').write_text(json.dumps({'nativeSha256':hashlib.sha256(raw).hexdigest(),'sourceSha256':hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),'rows':rows,'qualification':False},indent=2)+'\n')
