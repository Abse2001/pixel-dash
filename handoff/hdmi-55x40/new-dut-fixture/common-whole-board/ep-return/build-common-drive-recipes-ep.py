"""Four forward drives; exact compact excitation-only patches, identical context/mesh/loads."""
import pathlib,gzip,json,hashlib,copy,sys
from xml.etree import ElementTree as E
p=pathlib.Path(sys.argv[1]);raw=gzip.decompress((p/'deck.xml.gz').read_bytes());r=json.loads((p/'receipt.json').read_text());sha=lambda b:hashlib.sha256(b).hexdigest();assert sha(raw)==r['deckSha256'];base=E.fromstring(raw);props=base.find('.//Properties');ex=[q for q in props if q.tag=='Excitation'];assert len(ex)==2
recipes=[]
for lane in ['TX0','TX1','TX2','CLK']:
 pt=next(v for v in r['sourceAndReceiverPorts'] if v['name']=='source_'+lane);axis=pt['axis'];sign=1 if pt['NxyMm'][axis]>pt['PxyMm'][axis] else -1;changed=[];b=raw
 for leg in ['P','N']:
  before=next(v for v in props if v.get('Name')=='source_excite_'+leg);old=E.tostring(before);q=copy.deepcopy(before);le=next(v for v in props if v.get('Name')=='source_'+lane+'_'+leg+'_R');q.remove(q.find('Primitives'));q.append(copy.deepcopy(le.find('Primitives')));vec=[0.,0.,0.];vec[axis]=sign;q.set('Excite',','.join(map(str,vec)));new=E.tostring(q);assert b.count(old)==1;b=b.replace(old,new,1);changed.append({'name':q.get('Name'),'beforeXml':old.decode(),'afterXml':new.decode()})
 undo=b
 for c in reversed(changed):
  after=c['afterXml'].encode();before=c['beforeXml'].encode();assert undo.count(after)==1;undo=undo.replace(after,before,1)
 assert undo==raw,'context/mesh/geometry/load/source property changed beyond explicit excitation'
 recipes.append({'lane':lane,'drivePort':'source_'+lane,'mode':'differential','deckSha256':sha(b),'baseDeckSha256':sha(raw),'onlyExcitationPropertiesChanged':True,'all8TerminationsAndMeshByteEqualAfterExcitationUndo':True,'patches':changed})
result={'scope':'Four FORWARD differential drive recipes. Same whole board/all8 grounded ports/mesh. No march or native PEC qualification. Set field horizon from measured timestep with1e-100sentinel and record new runhash.','nativeSha256':r['nativeSha256'],'baseDeckSha256':sha(raw),'recipes':recipes,'reverseCasesNotYetRun':True,'passiveReciprocityNotAssumedNumerically':True,'producerSha256':sha(pathlib.Path(__file__).read_bytes())};(p/'forward-drive-recipes.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({v['lane']:v['deckSha256'] for v in recipes},indent=2))
