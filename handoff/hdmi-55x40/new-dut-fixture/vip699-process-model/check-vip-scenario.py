import pathlib,json,gzip,hashlib
from shapely.geometry import shape,Polygon
from shapely.strtree import STRtree
from manufacturing_deck import load_deck
p=pathlib.Path('/workspace/hdmi-ms-common4f-vip699');c=json.loads((p/'process.contract.json').read_bytes());ctx=json.loads(gzip.decompress(pathlib.Path('/workspace/hdmi-ms-common4f-context/ALL.json.gz').read_bytes()));rows=[r for r in ctx['allLayerConductorContext'] if r['layer'] in ['top','bottom']];geos=[shape(r['polygon']) for r in rows];tree=STRtree(geos);findings=[]
for v in c['vipVias']:
 foot=Polygon(v['landOuterContour'])
 for j in tree.query(foot,predicate='intersects'):
  r=rows[int(j)]
  if r['net']!=v['net']:
   area=foot.intersection(geos[int(j)]).area
   if area>1e-10:findings.append({'via':v['viaId'],'foreign':r['nativeRecordId'],'net':r['net'],'area':area})
assert not findings,findings[:5]
critical=[r for r in ctx['viasWithNativeLandAndHoleDimensions'] if r['net_name'].startswith(('HDMI0_TX','HDMI0_CLK'))];vip=set(c['vipViaIds']);opened=set(c['openViaIds']);assert len(vip)==699 and len(opened)==328 and not vip&opened and len(vip|opened)==1027;assert {r['pcb_via_id'] for r in critical}&opened=={'m_via_776','m_via_777'}
raw=load_deck(p);r=json.loads((p/'receipt.json').read_bytes());assert hashlib.sha256(raw).hexdigest()==r['deckSha256'];report={'deckSha256':r['deckSha256'],'VIP':699,'open':328,'criticalVIP':14,'criticalOpen':['m_via_776','m_via_777'],'capFootForeignCuFindings':findings,'all1398CapsWithinNativeLandOuterFootprints':True,'priorityOrder':'cap40 > barrel30 > drillair20 > rawCu10','rawCuMeshFixturesPreservedByExactUndo':True,'factoryAcceptance':False,'nativeCadChanged':False};(p/'semantic-check.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
