"""Local mesh planes only. No Cu/material/source/fixture edits and no solver launch."""
import pathlib,sys,json,gzip,hashlib,re,math,copy,shutil
import numpy as np
p=pathlib.Path(sys.argv[1]);c=pathlib.Path(sys.argv[2]);expected=sys.argv[3];out=pathlib.Path(sys.argv[4]);assert not out.exists();sha=lambda b:hashlib.sha256(b).hexdigest();cb=c.read_bytes();assert sha(cb)==expected;constraints=json.loads(cb);compressed=(p/'deck.xml.gz').read_bytes();base=gzip.decompress(compressed);m=json.loads((p/'receipt.json').read_bytes());assert sha(base)==m['deckSha256']==constraints['parentDeckSha256'];assert m['nativeSha256']==constraints['nativeSha256'];raw=base;replacements=[];axes=[];proof=[]
for k in ['X','Y','Z']:
 tag=re.search(('<'+k+'Lines>([^<]+)</'+k+'Lines>').encode(),raw);old=np.fromstring(tag[1].decode(),sep=',');added=constraints['additionalCoordinatesMm'].get(k,[]);assert all(math.isfinite(v) and old[0]<v<old[-1] for v in added);new=sorted(set(old.tolist()+added))
 # Only midpoint additions; all original planes and physical fixtures remain pinned.
 for iteration in range(24 if added else 1):
  d=np.diff(new);insert=[]
  if not added:break
  for i in range(1,len(d)):
   if d[i]>2.01*d[i-1]:insert.append((new[i]+new[i+1])/2)
   if d[i-1]>2.01*d[i]:insert.append((new[i-1]+new[i])/2)
  if not insert:break
  new=sorted(set(new+insert))
 assert iteration<23;assert all(v in new for v in old);assert min(np.diff(new))>1e-8,'near-duplicate planes require explicit computational review';xml=('<'+k+'Lines>'+','.join(format(v,'.17g') for v in new)+'</'+k+'Lines>').encode();before=tag[0];assert raw.count(before)==1;raw=raw.replace(before,xml,1);replacements.append({'axis':k,'beforeXml':before.decode(),'afterXml':xml.decode()});axes.append(np.array(new));proof.append({'axis':k,'beforeNodes':len(old),'afterNodes':len(new),'explicitAddedCoordinatesMm':added,'gradingAddedCoordinatesMm':[v for v in new if v not in old and v not in added],'minimumStepMm':float(min(np.diff(new))),'maximumStepMm':float(max(np.diff(new)))})
undo=raw
for v in reversed(replacements):undo=undo.replace(v['afterXml'].encode(),v['beforeXml'].encode(),1)
assert undo==base
nodes=math.prod(map(len,axes));minsteps=[float(min(np.diff(v))) for v in axes];dtUpper=1/(299792458*math.sqrt(sum(1/(v*.001)**2 for v in minsteps)));out.mkdir();recipe={'baseCompressedDeckPath':str((p/'deck.xml.gz').resolve()),'baseCompressedDeckSha256':sha(compressed),'baseDeckSha256':sha(base),'deckSha256':sha(raw),'replacements':replacements,'allNonGridBytesEqualAfterUndo':True};(out/'deck.recipe.json').write_text(json.dumps(recipe,indent=2)+'\n');new=copy.deepcopy(m);new.update(deckSha256=sha(raw),meshParentDeckSha256=sha(base),meshRecipeSha256=sha((out/'deck.recipe.json').read_bytes()),meshConstraintsSha256=sha(cb),meshTransformProducerSha256=sha(pathlib.Path(__file__).read_bytes()),serializedGeometryAndFixturesByteEqualToParent=True);new['mesh'].update(dimensions=list(map(len,axes)),cells=nodes,intervalCells=math.prod(len(v)-1 for v in axes),minimumGridStepMm=minsteps,vacuumCourantUpperBoundSeconds=dtUpper,approximateMinimumStepsFor1p2ns=math.ceil(1.2e-9/dtUpper));new.pop('compressedDeckSha256',None);new.pop('compressedDeckBytes',None);new['deckStoredAsRecipeOnly']=True;(out/'receipt.json').write_text(json.dumps(new,indent=2)+'\n');(out/'plan.json').write_text(json.dumps({'constraints':constraints,'axes':proof,'nodes':nodes,'parentNodes':m['mesh']['cells'],'nodeIncreaseFraction':nodes/m['mesh']['cells']-1,'estimatedNativePeakAtMeasured338BytesPerNode':nodes*338,'allNativeCuMaterialsSourcesLoadsFixturesByteEqual':True,'newOperatorNotYetBuilt':True,'minimumStepsCourantBoundFor1p2ns':math.ceil(1.2e-9/dtUpper),'pmlInnerBoxMm':[[float(v[8]),float(v[-9])] for v in axes]},indent=2)+'\n');print((out/'plan.json').read_text())
