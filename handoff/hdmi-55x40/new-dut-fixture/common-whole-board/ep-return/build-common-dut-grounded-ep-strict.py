#!/usr/bin/env python3
"""New hash-bound passive DUT fixture. No native board writes or implicit solver launch."""
import argparse,pathlib,json,gzip,hashlib,math,collections,shutil,sys,time
import numpy as np
import shapely
from shapely.geometry import shape,Point,Polygon,box
from shapely.ops import unary_union,split
from shapely.geometry import LineString
from xml.etree import ElementTree as E
p=argparse.ArgumentParser();p.add_argument('context',type=pathlib.Path);p.add_argument('native',type=pathlib.Path);p.add_argument('out',type=pathlib.Path);p.add_argument('--expected-native-sha256',required=True);p.add_argument('--expected-context-sha256',required=True);p.add_argument('--fine-step-mm',type=float,default=.125);p.add_argument('--via-wall-mm',type=float,required=True);p.add_argument('--copper',choices=['PEC','nominal-conductivity'],default='PEC');p.add_argument('--tan-delta',type=float,required=True);p.add_argument('--loss-reference-hz',type=float,default=3e9);p.add_argument('--source-r-ohm',type=float,default=100);p.add_argument('--load-r-ohm',type=float,default=100);p.add_argument('--receiver-cdiff-f',type=float,default=0);p.add_argument('--max-cells',type=int,default=3000000);p.add_argument('--max-model-bytes',type=int,default=100*2**20);p.add_argument('--drive',default='source_TX2');p.add_argument('--empty-operator',action='store_true');a=p.parse_args()
sha=lambda b:hashlib.sha256(b).hexdigest();start=time.monotonic()
assert not a.out.exists();assert shutil.disk_usage(a.out.parent).free>2**31
assert all(math.isfinite(v) for v in [a.fine_step_mm,a.via_wall_mm,a.tan_delta,a.loss_reference_hz,a.source_r_ohm,a.load_r_ohm,a.receiver_cdiff_f]),'nonfinite physical model parameter'
assert .0125<=a.fine_step_mm<=.2 and 0<a.via_wall_mm<=.05 and a.tan_delta>=0 and a.source_r_ohm>0 and a.load_r_ohm>0 and a.receiver_cdiff_f>=0
assert a.copper=='PEC', 'GLOBAL_FINITE_CU_UNSUPPORTED: via barrels are PEC; hybrid model not qualified'
assert a.receiver_cdiff_f==0, 'NONZERO_CDIFF_UNSUPPORTED: no differential-capacitor element emitted in this grounded fixture'
assert a.tan_delta==0, 'NONZERO_LOSS_UNQUALIFIED: only lossless control is admitted by this producer'
raw=a.native.read_bytes();raw=gzip.decompress(raw) if a.native.suffix=='.gz' else raw;assert sha(raw)==a.expected_native_sha256
ctxraw=gzip.decompress(a.context.read_bytes());assert sha(ctxraw)==a.expected_context_sha256;ctx=json.loads(ctxraw);assert ctx['nativeSha256']==sha(raw)
r=json.loads(raw);board=next(q for q in r if q['type']=='pcb_board');holes=[q for q in r if q['type']=='pcb_hole'];roi=ctx['roiMm'];lane=ctx['lane'];lys=['top','inner1','inner2','inner3','inner4','bottom'];zc=[.4987,.3742,.109,-.109,-.3742,-.4987];th=[.035,.0152,.0152,.0152,.0152,.035]
assert ctx['lane']=='ALL' and ctx['wholeBoardAllCopper']
ports=[]
for ln in ['TX0','TX1','TX2','CLK']:
 for side,ref,z,R in [('source','U_HDMI',.8,a.source_r_ohm),('receiver','J2',-.8,a.load_r_ohm)]:
  candidates=[v for v in ctx['terminals'] if v['ref']==ref and v['net'].startswith('HDMI0_'+ln+'_')];q={v['net'][-1]:v for v in candidates};assert set(q)=={'P','N'}
  P=np.array([q['P']['smtpad'][v] for v in ['x','y']]);N=np.array([q['N']['smtpad'][v] for v in ['x','y']]);delta=N-P;axis=int(np.argmax(abs(delta)));assert abs(delta[1-axis])<1e-3 and abs(delta[axis])>.2
  ports.append({'name':side+'_'+ln,'side':side,'lane':ln,'ref':ref,'PxyMm':P.tolist(),'NxyMm':N.tolist(),'axis':axis,'nativeVoltageDirection':'Positive V(P)-V(N); sortedintegrationaxis Weight=sign(N-P)','surfaceLayer':q['P']['smtpad']['layer'],'fixtureZmm':z,'Rohm':R,'PsourcePortId':q['P']['sourcePort']['source_port_id'],'NsourcePortId':q['N']['sourcePort']['source_port_id'],'PpcbPortId':q['P']['pcbPort']['pcb_port_id'],'NpcbPortId':q['N']['pcbPort']['pcb_port_id']})
assert a.drive in [v['name'] for v in ports]
# Reference fixture, not a replacement for actual chip power/return impedances.
sp={q['source_port_id']:q for q in r if q['type']=='source_port'};pp={q['pcb_port_id']:q for q in r if q['type']=='pcb_port'}
for port in ports:
 if port['side']=='source':anchor=next(q for q in r if q.get('pcb_smtpad_id')=='pcb_smtpad_1156');detour=anchor['x']
 else:
  mid=(port['PxyMm'][0]+port['NxyMm'][0])/2
  anchor=min([q for q in r if q.get('pcb_smtpad_id') in ['pcb_smtpad_591','pcb_smtpad_597','pcb_smtpad_603','pcb_smtpad_609','pcb_smtpad_615']],key=lambda q:abs(q['x']-mid));detour=-19.2
 port['groundContactXyMm']=[anchor['x'],(port['PxyMm'][1]+port['NxyMm'][1])/2] if port['side']=='source' else [anchor['x'],anchor['y']]
 port['groundAnchorPad']=anchor;port['groundAnchorSourcePort']=sp[pp[anchor['pcb_port_id']]['source_port_id']];port['groundDetourOtherCoordinateMm']=detour
 port['groundReturnScope']='Virtual raised PEC star-to-nativeGND pad connection. Sourcecontact lands on actualMS E_PAD65 nativeGND using a raisedzero-Y capplane return; its~4.5mmfixtureinductance is not deembedded or an idealdeviceground guarantee. Receiver adjacent J2 GND pad. Fixture return inductance/deembedding sensitivity required.'

# Smoothly graded mesh with critical signal bbox refined uniformly in projection; no hidden geometric snapping.
critical=[v for v in ctx['allLayerConductorContext'] if v['net'] in [f'HDMI0_{ln}_{leg}' for ln in ['TX0','TX1','TX2','CLK'] for leg in ['P','N']]];bounds=[shape(v['polygon']).bounds for v in critical]
def graded(lo,hi,criticalLo,criticalHi,extra):
 fine=a.fine_step_mm;start=max(lo,criticalLo-.4);stop=min(hi,criticalHi+.4)
 vals=list(np.arange(lo,start,.7))+list(np.arange(start,stop,fine))+list(np.arange(stop,hi,.7))+[lo,hi,start,stop]+extra
 fixed=sorted(set(v for v in extra if lo<=v<=hi));basevals=[v for v in vals if lo<=v<=hi and not any(abs(v-c)<.008 for c in fixed)]
 vals=sorted(basevals);out=[]
 for v in vals:
  if not out or v-out[-1]>.008:out.append(v)
 out=sorted(set(out+fixed));assert all(any(abs(v-c)<1e-12 for v in out) for c in fixed),'critical contact/cap coordinate lost'
 # Avoid adjacent grading jumps larger than2.01 by adding midpoint lines until stable.
 for _ in range(12):
  dif=np.diff(out);adds=[]
  for k in range(1,len(dif)):
   if dif[k]>2.01*dif[k-1]:adds.append((out[k]+out[k+1])/2)
   if dif[k-1]>2.01*dif[k]:adds.append((out[k-1]+out[k])/2)
  if not adds:break
  out=sorted(set(out+adds))
 return np.array(out)
axes=[]
for k in range(2):
 extra=[]
 for port in ports:
  star=(port['PxyMm'][k]+port['NxyMm'][k])/2;extra.append(star)
  anchor=port['groundContactXyMm'][k];extra.extend([anchor-.03,anchor,anchor+.03])
  if k==1-port['axis']:
   dd=port['groundDetourOtherCoordinateMm'];extra.extend([dd-.03,dd,dd+.03])
 for port in ports:
  for sign in ['P','N']:
   c=port[sign+'xyMm'][k];extra.extend([c-.03,c,c+.03])
 axes.append(graded(roi[k]-5,roi[k+2]+5,min(b[k] for b in bounds),max(b[k+2] for b in bounds),extra))
zlines=list(np.arange(-3.0,-.6,.15))+list(np.arange(.6,3.0001,.15))+[-3.0,3.0]
for z,t in zip(zc,th):zlines.extend([z-t/2,z,z+t/2])
for j in range(5):
 lower=zc[j+1]+th[j+1]/2;upper=zc[j]-th[j]/2;n=math.ceil((upper-lower)/.04);zlines.extend(np.linspace(lower,upper,n+1))
for port in ports:zlines.extend([port['fixtureZmm']-.03,port['fixtureZmm'],port['fixtureZmm']+.03])
zz=[]
for z in sorted(zlines):
 if not zz or z-zz[-1]>.003:zz.append(z)
axes.append(np.array(zz));cells=math.prod(len(v) for v in axes);minsteps=[float(min(np.diff(v))) for v in axes];dtUpper=1/(299792458*math.sqrt(sum(1/(s*.001)**2 for s in minsteps)))
# Accurate geometry is kept even when current mesh is deliberately a coarse admission/debug model.
pmlInner=[[float(v[8]),float(v[-9])] for v in axes]
assert pmlInner[0][0]<-28 and pmlInner[0][1]>28 and pmlInner[1][0]<-20.5 and pmlInner[1][1]>20.5 and pmlInner[2][0]<-1.33 and pmlInner[2][1]>1.33,'PML touches board/port air margin'
base={'scope':'NEW preliminary passive fixture. Not historical954455; not a board/electrical pass.','nativeSha256':sha(raw),'contextSha256':sha(ctxraw),'generatorSha256':sha(pathlib.Path(__file__).read_bytes()),'lane':lane,'sourceAndReceiverPorts':ports,'portFiles':{v['name']:{'voltage':v['name']+'_ut','current':v['name']+'_it'} for v in ports},'pmlInnerBoxMm':pmlInner,'declaredDomainPolicy':'Whole55x40nativeCu preserved. OffRFROI XYcoarse.7mm<=lambda/20inEr4.4at10GHz, farairZ.15mm; source/capcoordinates pinned andRFtarget.125mm preserved. Midpointgrading2.01 avoids pathological global1.8-ratio binaryoverrefinement. OffROI topology/model/boundaryconvergence NOTyetqualified.','mesh':{'dimensions':[len(v) for v in axes],'cells':cells,'minimumGridStepMm':minsteps,'vacuumCourantUpperBoundSeconds':dtUpper,'approximateMinimumStepsFor1p2ns':math.ceil(1.2e-9/dtUpper),'estimatedFieldOperatorBytesAt120PerCell':cells*120,'fineStepMm':a.fine_step_mm,'criticalContactAndCapCoordinatesPinned':True,'staircaseCopperRealizationNotYetVerified':True},'assumptions':{'stack':ctx['nominalStack'],'boardNativeThicknessMm':board['thickness'],'namedPresetPhysicalThicknessMm':1.0324,'copperModel':a.copper,'viaWallEngineeringAssumptionMm':a.via_wall_mm,'tanDeltaAtReference':a.tan_delta,'lossReferenceHz':a.loss_reference_hz,'receiverCdiffF':a.receiver_cdiff_f,'outerCopperBackground':'air, soldermask not modeled; mask/material corner required','actualMS7210OutputModel':False,'actualReceiverModel':False,'cableModel':False,'RsourceAndRloadAreEngineeringDifferentialReferences':True,'commonModeLoad':'All8ports use2x50ohm-to-native-local-GND engineering references (diff100/CM25). RaisedPEC returns/actualdriver/sink unknown; fixture deembedding and groundpath proofs required. Floating100 model is sensitivity only.','allEightDifferentialPortsTerminated':True,'allDrivesMustUseSameContextMeshAndAllOtherProperties':True},'calibration':{'idealTEMPreviouslyCheckedButNotTransferred':True,'sameSourceFixtureStandardsRequired':True,'sourceCurrentOperatorReadbackRequired':True,'signedNativeContourToIncidentWaveNotEstablished':True,'deembeddingPlanes':'Native U_HDMI P/N and native J2 P/N land centers; raised fixture parasitics must be removed using matching reference/thru.','applied':False},'excitedPort':a.drive,'bothExcitationDirectionsRequiredForTwoPortS':True,'emptyOperator':a.empty_operator,'boardQualified':False}
a.out.mkdir();(a.out/'plan.json').write_text(json.dumps(base,indent=2)+'\n')
if cells>a.max_cells:
 (a.out/'ADMISSION-REJECTED.json').write_text(json.dumps({'reason':'cell budget exceeded before deck generation','cells':cells,'maxCells':a.max_cells},indent=2)+'\n');raise SystemExit('ADMISSION REJECTED: '+str(cells)+' cells')
root=E.Element('openEMS');fd=E.SubElement(root,'FDTD',NumberOfTimesteps='1',endCriteria='1e-100',f_max='10000000000',OverSampling='4');E.SubElement(fd,'Excitation',Type='0',f0='5000000000',fc='5000000000');E.SubElement(fd,'BoundaryCond',**{v:'PML_8' for v in ['xmin','xmax','ymin','ymax','zmin','zmax']});cs=E.SubElement(root,'ContinuousStructure',CoordSystem='0');grid=E.SubElement(cs,'RectilinearGrid',DeltaUnit='.001')
for axis,vec in zip('XYZ',axes):E.SubElement(grid,axis+'Lines').text=','.join(format(v,'.17g') for v in vec)
props=E.SubElement(cs,'Properties');counter=0;partitionFallbacks=[]

def prop(kind,name,attrs={}):
 global counter
 q=E.SubElement(props,kind,dict(ID=str(counter),Name=name,**attrs));counter+=1;E.SubElement(q,'Primitives');return q

def cuboid(q,lo,hi,priority=10):
 b=E.SubElement(q.find('Primitives'),'Box',Priority=str(priority))
 for n,pt in [('P1',lo),('P2',hi)]:E.SubElement(b,n,{v:format(float(x),'.17g') for v,x in zip('XYZ',pt)})

def linpoly(q,g,z,t,priority=10):
 ps=[g] if g.geom_type=='Polygon' else list(g.geoms)
 for pg in ps:
  if pg.area<1e-15:continue
  pieces=[];pending=[pg]
  while pending:
   current=pending.pop()
   if not current.interiors:pieces.append(current);continue
   hole=Polygon(current.interiors[0]);yy=hole.representative_point().y;bb=current.bounds;cut=LineString([(bb[0]-1,yy),(bb[2]+1,yy)]);children=list(split(current,cut).geoms)
   if not (len(children)>1 and sum(len(v.interiors) for v in children)<len(current.interiors)):
    fallback=list(shapely.constrained_delaunay_triangles(current).geoms);assert unary_union(fallback).symmetric_difference(current).area<1e-9,'fallback triangulation lost copper'
    partitionFallbacks.append({'property':q.get('Name'),'areaMm2':current.area,'holes':len(current.interiors),'triangles':len(fallback)});pieces.extend(fallback);continue
   assert unary_union(children).symmetric_difference(current).area<1e-9
   pending.extend(children)
  clean=[]
  for pc in pieces:
   clipped=pc.intersection(pg);assert pc.symmetric_difference(clipped).area<1e-12,'partition lost finite copper'
   candidates=[];pendingGeometries=[clipped]
   while pendingGeometries:
    geo=pendingGeometries.pop()
    if geo.geom_type=='Polygon':candidates.append(geo)
    elif hasattr(geo,'geoms'):pendingGeometries.extend(geo.geoms)
    else:assert geo.area==0,'nonpolygon positive-area clipping' 
   for candidate in candidates:
    if candidate.geom_type!='Polygon' or candidate.area<=1e-15:continue
    clean.extend(shapely.constrained_delaunay_triangles(candidate).geoms if candidate.interiors else [candidate])
  assert unary_union(clean).symmetric_difference(pg).area<1e-9,'partition union mismatch'
  for pc in clean:
   assert pc.difference(pg).area<1e-15,'partition escaped actual copper'
   v=E.SubElement(q.find('Primitives'),'LinPoly',Priority=str(priority),Elevation=format(z,'.17g'),Length=format(t,'.17g'),NormDir='2')
   for x,y in list(pc.exterior.coords)[:-1]:E.SubElement(v,'Vertex',X1=format(x,'.17g'),X2=format(y,'.17g'))

if not a.empty_operator:
 # Finite-board dielectric, not air/dielectric extended past the actual PCB edge.
 outline=Polygon([(v['x'],v['y']) for v in board['outline']]);clipped=outline.intersection(box(*roi));eps=[4.1,4.23,4.4,4.23,4.1]
 for j in range(5):
  upper=zc[j]-th[j]/2;lower=zc[j+1]+th[j+1]/2;mat=prop('Material','dielectric_'+str(j));E.SubElement(mat,'Property',Epsilon=str(eps[j]),Kappa=str(2*math.pi*a.loss_reference_hz*8.8541878128e-12*eps[j]*a.tan_delta));linpoly(mat,clipped,lower,upper-lower,0)
 # Inter-copper gaps on outermost layers are bare-air in this declared mask-free model.
 # Internal thin-layer gaps use adjacent bulk dielectric; mask/material corners remain required.
 for j in range(6):
  mat=prop('Material','copper_layer_background_'+str(j));E.SubElement(mat,'Property',Epsilon=str(1 if j in [0,5] else eps[min(j,4)]));linpoly(mat,clipped,zc[j]-th[j]/2,th[j],0)
 # Native NPTH bores remain air. Barrel-land distinction explicit.
 for j,hole in enumerate(holes):
  diam=hole.get('hole_diameter',hole.get('diameter'))
  assert diam is not None
  air=prop('Material','NPTH_air_'+str(j));E.SubElement(air,'Property',Epsilon='1');cy=E.SubElement(air.find('Primitives'),'Cylinder',Priority='5',Radius=str(diam/2));E.SubElement(cy,'P1',X=str(hole['x']),Y=str(hole['y']),Z='-.5162');E.SubElement(cy,'P2',X=str(hole['x']),Y=str(hole['y']),Z='.5162')
 groups=collections.defaultdict(list)
 for v in ctx['allLayerConductorContext']:groups[(v['layer'],v['net'])].append(shape(v['polygon']))
 for (ly,net),geoms in groups.items():
  material=prop('Metal' if a.copper=='PEC' else 'Material','cu_'+ly+'_'+net)
  if a.copper!='PEC':E.SubElement(material,'Property',Kappa='58000000')
  i=lys.index(ly);g=unary_union(geoms);linpoly(material,g,zc[i]-th[i]/2,th[i])
 barrel=prop('Metal','via_barrels_engineering_wall');airhole=prop('Material','via_air_bores');E.SubElement(airhole,'Property',Epsilon='1')
 for v in ctx['viasWithNativeLandAndHoleDimensions']:
  inner=v['hole_diameter']/2;outer=inner+a.via_wall_mm;assert outer<=v['outer_diameter']/2,'assumed barrel wall exceeds native land'
  annulus=Point(v['x'],v['y']).buffer(outer,quad_segs=16).difference(Point(v['x'],v['y']).buffer(inner,quad_segs=16));linpoly(barrel,annulus,-.5162,1.0324)
  cy=E.SubElement(airhole.find('Primitives'),'Cylinder',Priority='5',Radius=str(inner));E.SubElement(cy,'P1',X=str(v['x']),Y=str(v['y']),Z='-.5162');E.SubElement(cy,'P2',X=str(v['x']),Y=str(v['y']),Z='.5162')
for port in ports:
 axis=port['axis'];other=1-axis;xyP=port['PxyMm'];xyN=port['NxyMm'];z=port['fixtureZmm'];sign=1 if xyN[axis]>xyP[axis] else -1
 star=np.mean([xyP,xyN],axis=0);anchor=port['groundAnchorPad'];gxy=np.array(port['groundContactXyMm']);surface=.5162 if z>0 else -.5162
 tabs=prop('Metal',port['name']+'_raised_contacts')
 for leg,xy in [('P',xyP),('N',xyN)]:
  if not a.empty_operator:
   lower=[xy[0]-.03,xy[1]-.03,min(surface,z)];upper=[xy[0]+.03,xy[1]+.03,max(surface,z)];outward=(-sign if leg=='P' else sign);lower[axis]=xy[axis]-.06 if outward<0 else xy[axis];upper[axis]=xy[axis] if outward<0 else xy[axis]+.06;cuboid(tabs,lower,upper,20)
  low=np.array([xy[0]-.03,xy[1]-.03,z-.03]);high=np.array([xy[0]+.03,xy[1]+.03,z+.03]);low[axis]=min(xy[axis],star[axis]);high[axis]=max(xy[axis],star[axis])
  R=prop('LumpedElement',port['name']+'_'+leg+'_R',{'Direction':str(axis),'Caps':'1','R':str(port['Rohm']/2)});cuboid(R,low,high,30)
  w=sign if leg=='P' else -sign
  if port['name']==a.drive:
   vec=[0.,0.,0.];vec[axis]=sign;ex=prop('Excitation','source_excite_'+leg,{'Type':'0','Excite':','.join(map(str,vec))});cuboid(ex,low,high,30)
  u0=np.array([star[0],star[1],z]);u1=u0.copy();u0[axis]=min(xy[axis],star[axis]);u1[axis]=max(xy[axis],star[axis]);pr=prop('ProbeBox',port['name']+'_'+leg+'_ut',{'Type':'0','Weight':str(w),'NormDir':'-1'});cuboid(pr,u0,u1,30)
  il=low.copy();ih=high.copy();il[axis]=ih[axis]=(xy[axis]+star[axis])/2;pr=prop('ProbeBox',port['name']+'_'+leg+'_it',{'Type':'1','Weight':str(w),'NormDir':str(axis)});cuboid(pr,il,ih,30)
 # Initial cap-plane branch has ZERO extent along R axis: no longitudinal PEC bypass.
 ground=prop('Metal',port['name']+'_virtual_local_GND_return');detour=port['groundDetourOtherCoordinateMm'];s1=star.copy();s1[other]=detour;s2=s1.copy();s2[axis]=gxy[axis];path=[star,s1,s2,gxy]
 for i,(u,v) in enumerate(zip(path,path[1:])):
  lo=[min(u[0],v[0]),min(u[1],v[1]),z-.03];hi=[max(u[0],v[0]),max(u[1],v[1]),z+.03]
  for k in range(2):
   if lo[k]==hi[k] and not(i==0 and k==axis):lo[k]-=.03;hi[k]+=.03
  cuboid(ground,lo,hi,20)
 if not a.empty_operator:cuboid(ground,[gxy[0]-.03,gxy[1]-.03,min(z,surface)],[gxy[0]+.03,gxy[1]+.03,max(z,surface)],20)
base['portFiles']={v['name']:{leg:{'voltage':v['name']+'_'+leg+'_ut','current':v['name']+'_'+leg+'_it'} for leg in ['P','N']} for v in ports}
base['fixtureReference']='Grounded2x50 nominal engineering reference; P/N voltage to star; current sign -nativeH intoDUT. Vdiff=VP-VN,Idiff=(IP-IN)/2,Vcm=(VP+VN)/2,Icm=IP+IN. No device/compliance claim.'
base['fixedHorizonSentinel']='1e-100 disables practical earlystop withNrTS hardcap; not physical residual criterion. Accepted-44.76 applies aftercapture separately.'
rawxml=E.tostring(root);assert len(rawxml)<=a.max_model_bytes,'model byte budget exceeded';gz=gzip.compress(rawxml,mtime=0);assert shutil.disk_usage(a.out).free-len(gz)>2**31
(a.out/'deck.xml.gz').write_bytes(gz);base.update({'deckSha256':sha(rawxml),'compressedDeckSha256':sha(gz),'uncompressedDeckBytes':len(rawxml),'compressedDeckBytes':len(gz),'propertyCount':counter,'exactPartitionFallbacks':partitionFallbacks,'elapsedBuildSeconds':time.monotonic()-start,'preprocessingRan':False,'marchingRan':False,'launchAllowed':False});(a.out/'receipt.json').write_text(json.dumps(base,indent=2)+'\n');print(json.dumps(base,indent=2))
