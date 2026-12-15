"""Bind public catalog identities to exact selected native MPNs; not stock approval."""
import argparse,gzip,hashlib,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('native',type=Path);p.add_argument('output',type=Path);a=p.parse_args();here=Path(__file__).resolve().parent;H=lambda b:hashlib.sha256(b).hexdigest();b=a.native.read_bytes();b=gzip.decompress(b)if b[:2]==b'\x1f\x8b'else b
e=json.loads((here/'catalogue-evidence.json').read_bytes());assert H(b)==e['basisNativeSha256'];r=json.loads(b);sources={q['source_component_id']:q for q in r if q['type']=='source_component'};overlay=json.loads((here/'supplier-mappings.json').read_bytes())['supplierMappings'];verified=[]
for f in e['facts']:
 s=sources[f['sourceComponentId']];assert s['name']==f['reference']and s['manufacturer_part_number']==f['exactMpn'];raw=(here/f['productEvidence']).read_bytes();assert H(raw)==f['productEvidenceSha256'];j=json.loads(raw)
 assert j['@type']=='Product'and j['sku']==f['lcsc']and j['mpn']==f['exactMpn']and j['brand']['name']==f['manufacturerCatalogLabel'];assert any(q['name']=='Package'and q['value']==f['package']for q in j['additionalProperty']);assert j['offers']['url']==f['sourceUrl'];assert overlay[f['exactMpn']]==dict(lcsc=f['lcsc'],sourceUrl=f['sourceUrl'])
 old=s.get('supplier_part_numbers',{}).get('jlcpcb',[]);assert not old or old==[f['lcsc']],'Overlay conflicts with authored source assignment'
 verified.append(dict(reference=f['reference'],exactMpn=f['exactMpn'],manufacturer=f['manufacturerCatalogLabel'],lcsc=f['lcsc'],sourceUrl=f['sourceUrl'],observedAvailability=j['offers']['availability'],observedInventoryLevel=j['offers']['inventoryLevel'],sourceComponentCanonicalSha256=H(json.dumps(s,sort_keys=True,separators=(',',':')).encode())))
assert len(verified)==2 and len(overlay)==2
out=dict(nativeSha256=H(b),evidenceSha256=H((here/'catalogue-evidence.json').read_bytes()),overlaySha256=H((here/'supplier-mappings.json').read_bytes()),verifiedExactIdentities=verified,passed=True,stockOrLeadTimeGuaranteed=False,factorySourcingAcceptance=False,factoryOrientationApproved=False,manufacturingApproval=False,scope=__doc__);a.output.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
