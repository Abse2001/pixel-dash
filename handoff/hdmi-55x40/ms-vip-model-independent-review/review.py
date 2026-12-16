import os,sys,resource
os.environ['OPENBLAS_NUM_THREADS']='1';resource.setrlimit(resource.RLIMIT_AS,(3*2**30,3*2**30));sys.path.insert(0,'/workspace/hdmi-ms-dut-fixture')
from pathlib import Path
import json,hashlib,re,gzip,math
from xml.etree import ElementTree as E
from deck_recipe import load_deck
from manufacturing_deck import apply_process
p=Path('/workspace/hdmi-ms-common4f-vip699');H=lambda b:hashlib.sha256(b).hexdigest();c=json.loads((p/'process.contract.json').read_bytes());recipe=json.loads((p/'manufacturing.recipe.json').read_bytes());assert H((p/'process.contract.json').read_bytes())==recipe['processContractSha256'];assert c['factoryAcceptance']is False and not c['nativeCamEco']and not c['fillMaterialKnown'];vip=set(c['vipViaIds']);opened=set(c['openViaIds']);assert len(vip)==699 and len(opened)==328 and not vip&opened
nb=gzip.decompress(Path('/workspace/hdmi-ms-connector-paste-v1/candidate.circuit.json.gz').read_bytes());assert H(nb)==c['nativeSha256'];native=json.loads(nb);vias={q['pcb_via_id']:q for q in native if q['type']=='pcb_via'};assert set(vias)==vip|opened;caps={v['viaId']:v for v in c['vipVias']};assert set(caps)==vip
for n,v in caps.items():
 q=vias[n];assert v['xyMm']==[q['x'],q['y']]and v['holeDiameterMm']==q['hole_diameter']and v['landOuterDiameterMm']==q['outer_diameter'];assert H(json.dumps(q,sort_keys=True,separators=(',',':')).encode())==v['nativeViaSha256']
 for x,y in v['landOuterContour']:assert abs(math.hypot(x-q['x'],y-q['y'])-q['outer_diameter']/2)<1e-8
 assert q['hole_diameter']/2+.025<q['outer_diameter']/2
base=load_deck(Path(recipe['baseMeshModelDirectory']));assert H(base)==recipe['baseMeshDeckSha256'];raw,_=apply_process(base,c);assert H(raw)==recipe['deckSha256'];app=re.findall(rb'<Metal\b[^>]*Name="nominal_vip_outer_caps_[^"]*"[^>]*>.*?</Metal>',raw,re.S);assert app;count=0
for b in app:
 root=E.fromstring(b)
 for v in root.findall('Primitives/LinPoly'):
  assert v.attrib['Priority']=='40'and v.attrib['NormDir']=='2'and float(v.attrib['Length'])==.035;assert float(v.attrib['Elevation'])in [.4812,-.5162];count+=1
assert count==1398
undo=raw
for b in app:assert undo.count(b)==1;undo=undo.replace(b,b'',1)
for tag,name,prim,old,new,n in [('Material','via_air_bores','Cylinder',5,20,1027),('Metal','via_barrels_engineering_wall','LinPoly',10,30,2054)]:
 pat=('<'+tag+r'\b(?=[^>]*\bName="'+name+r'")[^>]*>.*?</'+tag+'>').encode();m=re.search(pat,undo,re.S);assert m;part=m[0];needle=('<'+prim+' Priority="'+str(new)+'"').encode();assert part.count(needle)==n;back=part.replace(needle,('<'+prim+' Priority="'+str(old)+'"').encode());undo=undo[:m.start()]+back+undo[m.end():]
assert undo==base
plan=json.loads((p/'plan.json').read_bytes());assert len(plan['criticalVipIds'])==14 and set(plan['criticalOpenIds'])=={'m_via_776','m_via_777'}
report={'passed':True,'scope':'Nominal model transformation only; no solver/hardware/manufacturing claim.','nativeSha256':H(nb),'baseDeckSha256':H(base),'capDeckSha256':H(raw),'contractSha256':H((p/'process.contract.json').read_bytes()),'capPrimitiveCount':count,'capZslabsMm':[[.4812,.5162],[-.5162,-.4812]],'nativeViaCoordinatesDiametersAndRowHashesMatch':True,'allCapVerticesOnExistingCircularLandOuterRadius':True,'exactIndependentUndoRestoresEveryBaseByte':True,'priorityOrder':'cap40 > annularbarrel30 > drillair20 > rawCu10','priorityCounts':{'airCylinders':1027,'annularBarrelLinPolyPieces':2054},'solidBarrelSubstitutionMade':False,'nominalOnly':True,'factoryAcceptance':False,'nativeCamChanged':False,'criticalVIP':plan['criticalVipIds'],'criticalOpen':plan['criticalOpenIds'],'operatorReadbackPending':True,'peakRssBytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024}
Path('/workspace/hdmi-vip-independent/static-review.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
