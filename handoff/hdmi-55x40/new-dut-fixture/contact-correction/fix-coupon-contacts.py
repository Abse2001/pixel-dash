import pathlib,json,hashlib,copy,sys
from xml.etree import ElementTree as E
p=pathlib.Path('/workspace/hdmi-ms-dut-fixture');old=p/'source-air100-wideH';out=p/'source-air100-outward';assert not out.exists();raw=(old/'deck.xml').read_bytes();t=E.fromstring(raw);props=t.find('.//Properties');proof=[]
for name in ['source_raised_contacts','coupon_pad_bridges']:
 q=next(v for v in props if v.get('Name')==name)
 for box in q.findall('Primitives/Box'):
  lo=box.find('P1');hi=box.find('P2');mid=(float(lo.get('Y'))+float(hi.get('Y')))/2
  P=-16.550058;N=-16.049932;assert min(abs(mid-P),abs(mid-N))<1e-8
  if abs(mid-P)<1e-8:lo.set('Y',str(mid-.06));hi.set('Y',str(mid))
  else:lo.set('Y',str(mid));hi.set('Y',str(mid+.06))
  proof.append({'property':name,'endpointY':mid,'newY':[float(lo.get('Y')),float(hi.get('Y'))]})
variant=E.tostring(t);out.mkdir();(out/'deck.xml').write_bytes(variant);m=json.loads((old/'input.json').read_bytes());m.update({'deckSha256':hashlib.sha256(variant).hexdigest(),'parentDeckSha256':hashlib.sha256(raw).hexdigest(),'contactFix':'tabs extend outward only from endpointplanes, no PECinside resistor interval','contactChanges':proof,'scope':'Corrected isolated AIR fixture; no PCB changes or fullDUT calibration claim.'});(out/'input.json').write_text(json.dumps(m,indent=2)+'\n')
