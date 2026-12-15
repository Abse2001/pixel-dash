import pathlib,json,gzip,hashlib,sys
from xml.etree import ElementTree as E
p=pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else pathlib.Path(__file__).parent/'all-four-lanes';sha=lambda b:hashlib.sha256(b).hexdigest();rows=[]
for lane in ['TX0','TX1','TX2','CLK']:
 ids=[]
 for drive in ['forward','reverse']:
  d=p/(lane+'-'+drive);raw=gzip.decompress((d/'deck.xml.gz').read_bytes());r=json.loads((d/'receipt.json').read_bytes());assert sha(raw)==r['deckSha256'];t=E.fromstring(raw);props=t.find('.//Properties');ex=[q for q in props if q.tag=='Excitation'];assert len(ex)==1;props.remove(ex[0]);identity=sha(E.tostring(t));ids.append(identity)
  proof={'nativeSha256':r['nativeSha256'],'deckSha256':sha(raw),'fixtureInvariantSha256':identity,'excitedPort':r['excitedPort'],'scope':'All XML except physical excitation element remains bound; no physical simulation/calibration pass.'};(d/'fixture-binding.json').write_text(json.dumps(proof,indent=2)+'\n')
 assert ids[0]==ids[1];rows.append({'lane':lane,'fixtureInvariantSha256':ids[0],'forwardReverseAllNonExcitationElementsEqual':True})
(p/'fixture-invariants.json').write_text(json.dumps(rows,indent=2)+'\n')
