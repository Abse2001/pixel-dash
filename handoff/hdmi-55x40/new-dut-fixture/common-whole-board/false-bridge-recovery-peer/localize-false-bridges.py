#!/usr/bin/env python3
"""Read existing PEC edges only; no field solve, native edit or model write."""
import argparse,pathlib,json,gzip,hashlib,xml.etree.ElementTree as E,struct,base64,zlib,collections,math
import numpy as np
import scipy.sparse as sp
from scipy.sparse.csgraph import breadth_first_order
from shapely.geometry import shape,Point
from shapely.ops import unary_union,nearest_points
p=argparse.ArgumentParser();p.add_argument('model',type=pathlib.Path);p.add_argument('context',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args();top=json.loads((a.model/'pec-topology.json').read_bytes());raw=(a.model/'operator_dump.vtr').read_bytes();assert hashlib.sha256(raw).hexdigest()==top['operatorSha256'];tree=E.fromstring(raw);data={};coords=[];coordElements=tree.findall('.//Coordinates/DataArray')
for q in tree.findall('.//DataArray'):
 if q.get('Name') not in ['vv','vi'] and q not in coordElements:continue
 text=''.join((q.text or '').split());n=struct.unpack('<I',base64.b64decode(text[:8])[:4])[0];sz=4*(3+n);cut=4*((sz+2)//3);v=struct.unpack('<'+'I'*(3+n),base64.b64decode(text[:cut])[:sz]);buf=base64.b64decode(text[cut:]);pieces=[];offset=0
 for count in v[3:]:pieces.append(zlib.decompress(buf[offset:offset+count]));offset+=count
 assert offset==len(buf);arr=np.frombuffer(b''.join(pieces),dtype='<f4' if q.get('type')=='Float32' else '<f8');assert np.isfinite(arr).all()
 if q in coordElements:coords.append(arr*1000)
 else:data[q.get('Name')]=arr
X,Y,Z=[len(c) for c in coords];N=X*Y*Z;vv=data['vv'].reshape(Z,Y,X,3);vi=data['vi'].reshape(Z,Y,X,3);pec=(vv==0)&(vi==0);rr=[];cc=[]
for axis in range(3):
 ijk=np.argwhere(pec[...,axis]);ijk=ijk[ijk[:,2-axis]<[Z,Y,X][2-axis]-1];s=(ijk[:,0]*Y+ijk[:,1])*X+ijk[:,2];rr.append(s);cc.append(s+[1,X,X*Y][axis])
rr=np.concatenate(rr);cc=np.concatenate(cc);G=sp.csr_matrix((np.ones(len(rr),dtype=np.int8),(rr,cc)),shape=(N,N));del vv,vi,data,tree,raw
ctxraw=gzip.decompress(a.context.read_bytes());ctx=json.loads(ctxraw);assert ctx['nativeSha256']==top['nativeSha256'];nets=['HDMI0_TX1_P','HDMI0_TX1_N','HDMI0_TX0_P','HDMI_I2C_SDA'];groups=collections.defaultdict(list);records=collections.defaultdict(list)
for q in ctx['allLayerConductorContext']:
 if q['net'] in nets:groups[(q['layer'],q['net'])].append(shape(q['polygon']));records[(q['layer'],q['net'])].append(q)
geo={k:unary_union(v) for k,v in groups.items()};via=[v for v in ctx['viasWithNativeLandAndHoleDimensions'] if v['net_name'] in nets];del ctx,groups
layers=['top','inner1','inner2','inner3','inner4','bottom'];zc=[.4987,.3742,.109,-.109,-.3742,-.4987];th=[.035,.0152,.0152,.0152,.0152,.035]
def xyz(node):
 z=node//(X*Y);v=node-z*X*Y;y=v//X;x=v-y*X;return [float(coords[0][x]),float(coords[1][y]),float(coords[2][z])]
def node(ijk):return (int(ijk[2])*Y+int(ijk[1]))*X+int(ijk[0])
def labels(pt,selected):
 x,y,z=pt;point=Point(x,y);out=[]
 for ly,zz,t in zip(layers,zc,th):
  if abs(z-zz)<=t/2+1e-9:
   for net in selected:
    if (ly,net) in geo and geo[(ly,net)].covers(point):out.append(net)
 for v in via:
  rad=math.hypot(x-v['x'],y-v['y'])
  if v['net_name'] in selected and abs(z)<=.5162+1e-9 and v['hole_diameter']/2-1e-9<=rad<=v['hole_diameter']/2+.025+1e-9:out.append(v['net_name'])
 return sorted(set(out))
def path(s,t):
 order,pred=breadth_first_order(G,s,directed=False,return_predecessors=True);assert pred[t]>=0 or s==t;out=[t]
 while out[-1]!=s:out.append(int(pred[out[-1]]));assert len(out)<N
 return out[::-1],len(order)
def analyze(label,s,t,selected):
 seq,componentCount=path(s,t);rows=[{'node':int(n),'xyzMm':xyz(n),'nativeNetAtNode':labels(xyz(n),selected)} for n in seq];classified=[(i,q) for i,q in enumerate(rows) if q['nativeNetAtNode']];transitions=[]
 for (ia,qa),(ib,qb) in zip(classified,classified[1:]):
  if not set(qa['nativeNetAtNode'])&set(qb['nativeNetAtNode']):
   span=rows[max(0,ia-2):min(len(rows),ib+3)];transitions.append({'lastNativeClassIndex':ia,'firstOtherNativeClassIndex':ib,'span':span})
 return {'case':label,'pathEdges':len(seq)-1,'componentReachableNodes':componentCount,'classifiedNodes':len(classified),'nativeClassTransitions':transitions,'path':rows}
TX1=analyze('TX1P-to-TX1N',node(top['terminals']['source_TX1']['P']['indexXYZ']),node(top['terminals']['source_TX1']['N']['indexXYZ']),['HDMI0_TX1_P','HDMI0_TX1_N'])
alias=top['foreignCopperAliases'][0];xy=alias['firstXYmm'];zidx=int(np.argmin(abs(coords[2]-zc[layers.index(alias['layer'])])));candidates=[]
for axis in [0,1]:
 indices=[]
 for k in range(2):
  values=(coords[k][:-1]+coords[k][1:])/2 if k==axis else coords[k];i=int(np.argmin(abs(values-xy[k])));indices.append(i)
 x,y=indices
 if abs(((coords[axis][indices[axis]]+coords[axis][indices[axis]+1])/2)-xy[axis])<1e-7 and abs(coords[1-axis][indices[1-axis]]-xy[1-axis])<1e-7 and pec[zidx,y,x,axis]:candidates.append({'axis':axis,'indexXYZ':[x,y,zidx],'start':xyz(node([x,y,zidx])),'end':xyz(node([x+(axis==0),y+(axis==1),zidx]))})
assert len(candidates)==1;edge=candidates[0];TX0=analyze('TX0P-source-to-foreign-SDA-interior',node(top['terminals']['source_TX0']['P']['indexXYZ']),node(edge['indexXYZ']),['HDMI0_TX0_P','HDMI_I2C_SDA'])
gaps=[]
for (ly,n0),g0 in geo.items():
 for n1 in (['HDMI0_TX1_N'] if n0=='HDMI0_TX1_P' else ['HDMI_I2C_SDA'] if n0=='HDMI0_TX0_P' else []):
  if (ly,n1) in geo:
   p0,p1=nearest_points(g0,geo[(ly,n1)]);gaps.append({'layer':ly,'netA':n0,'netB':n1,'continuousNativeGapMm':g0.distance(geo[(ly,n1)]),'nearestNativePoints':[list(p0.coords)[0],list(p1.coords)[0]],'proposedSeparatingPlaneThroughGapMidpointMm':[(p0.x+p1.x)/2,(p0.y+p1.y)/2]})
report={'reviewerSha256':hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),'nativeSha256':top['nativeSha256'],'operatorSha256':top['operatorSha256'],'deckSha256':top['deckSha256'],'actualForeignAliasEdge':edge,'TX1':TX1,'TX0':TX0,'sameLayerNativeGapCandidates':gaps,'scope':'Read-only shortest actual PEC edge paths and native planar/engineering-barrel membership. Mesh artifacts do not modify or invalidate native206/0/0. Suggested mesh planes require fresh SI operator testing; no field solve or convergence claim.'};a.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'TX1Edges':TX1['pathEdges'],'TX1Transitions':TX1['nativeClassTransitions'],'TX0Edges':TX0['pathEdges'],'TX0Transitions':TX0['nativeClassTransitions'],'aliasEdge':edge,'gapCandidates':gaps},indent=2))
