"""Prepare existing-grid post-plane observations and independently declared baseband source."""
import pathlib,json,hashlib,re,xml.etree.ElementTree as E,bisect
from manufacturing_deck import load_deck
sha=lambda b:hashlib.sha256(b).hexdigest();base=pathlib.Path('/workspace/hdmi-ms-common4f-vip699');out=pathlib.Path('/workspace/hdmi-ms-common4f-post-plane-baseband');assert not out.exists();raw=load_deck(base);meta=json.loads((base/'receipt.json').read_bytes());assert sha(raw)==meta['deckSha256'];axes=[[float(s) for s in re.search(('<'+axis+'Lines>(.*?)</'+axis+'Lines>').encode(),raw).group(1).decode().split(',')] for axis in 'XYZ'];counter=max(int(v) for v in re.findall(rb'\bID="(\d+)"',raw))+1;added=[];contracts=[]
def probe(name,typ,weight,norm,lo,hi):
 global counter
 assert name.encode() not in raw
 p=E.Element('ProbeBox',ID=str(counter),Name=name,Type=str(typ),Weight=str(weight),NormDir=str(norm));counter+=1;pr=E.SubElement(p,'Primitives');box=E.SubElement(pr,'Box',Priority='30');E.SubElement(box,'P1',**dict(zip('XYZ',map(str,lo))));E.SubElement(box,'P2',**dict(zip('XYZ',map(str,hi))));added.append(E.tostring(p));contracts.append({'name':name,'type':typ,'weight':weight,'normDir':norm,'startMm':lo,'stopMm':hi})
def hcontour(name,xy,foot,z,sign):
 lo=[];hi=[]
 for k in range(2):
  i=bisect.bisect_left(axes[k],foot[0][k])-1;j=bisect.bisect_right(axes[k],foot[1][k]);assert i>=0 and j<len(axes[k]);lo.append(axes[k][i]);hi.append(axes[k][j])
 assert all(lo[k]<foot[0][k] and hi[k]>foot[1][k] for k in range(2));probe(name,1,sign,2,lo+[z],hi+[z])
for p in meta['sourceAndReceiverPorts']:
 axis=p['axis'];other=1-axis;xyP=p['PxyMm'];xyN=p['NxyMm'];star=[(a+b)/2 for a,b in zip(xyP,xyN)];sgn=1 if xyN[axis]>xyP[axis] else -1;side=1 if p['fixtureZmm']>0 else -1;surface=side*.5162;candidates=[v for v in axes[2] if side*v>.5162+1e-8 and side*v<.77-1e-8];assert candidates;z=min(candidates,key=lambda v:abs(v-surface));gxy=p['groundContactXyMm'];detour=p['groundDetourOtherCoordinateMm'];s1=star.copy();s1[other]=detour;s2=s1.copy();s2[axis]=gxy[axis];path=[star,s1,s2,gxy]
 for leg,xy in [('P',xyP),('N',xyN)]:
  lo=[star[0],star[1],z];hi=lo.copy();lo[axis]=min(xy[axis],star[axis]);hi[axis]=max(xy[axis],star[axis]);probe(p['name']+'_post_'+leg+'_ut',0,sgn if leg=='P' else -sgn,-1,lo,hi)
  fl=[xy[0]-.03,xy[1]-.03];fh=[xy[0]+.03,xy[1]+.03];outward=-sgn if leg=='P' else sgn;fl[axis]=xy[axis]-.06 if outward<0 else xy[axis];fh[axis]=xy[axis] if outward<0 else xy[axis]+.06;hcontour(p['name']+'_post_'+leg+'_it',xy,[fl,fh],z,side)
 segments=[]
 for j,(u,v) in enumerate(zip(path,path[1:])):
  changed=[k for k in range(2) if abs(v[k]-u[k])>1e-12]
  if not changed:continue
  assert len(changed)==1;k=changed[0];lo=[min(u[0],v[0]),min(u[1],v[1]),z];hi=[max(u[0],v[0]),max(u[1],v[1]),z];name=p['name']+'_post_ground_reference_'+str(j)+'_ut';probe(name,0,1 if v[k]>u[k] else -1,-1,lo,hi);segments.append(name)
 hcontour(p['name']+'_post_ground_it',gxy,[[gxy[0]-.03,gxy[1]-.03],[gxy[0]+.03,gxy[1]+.03]],z,side)
 p['postPlaneObservation']={'zMm':z,'nearestExistingPlaneStrictlyBetweenOuterCuAndRSlab':True,'nativeSurfaceMm':surface,'heightOutsideNativeCuMm':abs(z-surface),'addedGroundReferenceSegments':segments,'legVoltagePlusSumReferenceSegmentsIsPathVoltageToActualGroundPost':True,'outwardPostHWeight':side,'lowerStarPointByItselfIsNotGround':True,'noNativePadDeembeddingClaim':True}
old=b'<Excitation Type="0" f0="5000000000" fc="5000000000" />';new=b'<Excitation Type="0" f0="0" fc="10000000000" />';assert raw.count(old)==1;addition=b''.join(added);variant=raw.replace(old,new,1).replace(b'</Properties>',addition+b'</Properties>',1);assert variant.replace(addition+b'</Properties>',b'</Properties>',1).replace(new,old,1)==raw;out.mkdir();recipe={'baseModelDirectory':str(base),'baseDeckSha256':sha(raw),'oldSourceXml':old.decode(),'newSourceXml':new.decode(),'addedPropertiesXml':addition.decode(),'deckSha256':sha(variant)};(out/'measurement.recipe.json').write_text(json.dumps(recipe,indent=2)+'\n');meta.update({'deckSha256':sha(variant),'parentDeckSha256':sha(raw),'sourceWaveletChanged':'Gaussian0/10GHz, separately declared; same10GHzfmax','measurementOnlyGeometryChange':True,'allPhysicalGeometryMaterialMeshRAndNativeCuUnchanged':True,'measurementProbeContracts':contracts,'operatorEqualityNotYetVerified':True,'longMarchAuthorized':False});(out/'receipt.json').write_text(json.dumps(meta,indent=2)+'\n');print(json.dumps({'deckSha256':sha(variant),'additionalProbes':len(contracts),'planes':[(p['name'],p['postPlaneObservation']['zMm']) for p in meta['sourceAndReceiverPorts']],'allParentBytesRestoredAfterExplicitUndo':True},indent=2))
