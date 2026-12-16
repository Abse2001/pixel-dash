#!/usr/bin/env python3
"""Independent literal catalogue/native/BOM identity peer, no network or mutations."""
import pathlib,csv,json,gzip,hashlib,collections,copy
R=pathlib.Path(__file__).resolve().parents[3];P=pathlib.Path(__file__).parent;H=lambda b:hashlib.sha256(b).hexdigest();B=R/'handoff/hdmi-55x40/ms7210-minimal-clearance/exact-sourcing/assembly-overlay-replay';bomraw=(B/'bom.csv').read_bytes();summary=json.loads((P/'summary.json').read_text());assert H(bomraw)==summary['bomSha256']=='fde5bc230da9ff4c07848cad46c8a2231bfc7b4e3b187a34322d77c840529c33'
for line in (P/'SHA256SUMS').read_text().splitlines():
 sha,name=line.split(None,1);assert H((P/name.strip()).read_bytes())==sha
raw=gzip.decompress(pathlib.Path('/workspace/hdmi-ms-connector-paste-v1/candidate.circuit.json.gz').read_bytes());assert H(raw)==json.loads((B/'replay-receipt.json').read_text())['nativeSha256']=='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6';native=json.loads(raw);ss={q['name']:q for q in native if q['type']=='source_component'};overlay=json.loads((B.parent/'supplier-mappings.json').read_text());assert H((B.parent/'supplier-mappings.json').read_bytes())==json.loads((B/'replay-receipt.json').read_text())['supplierMappingsSha256'];rows=list(csv.DictReader(bomraw.decode().splitlines()));records=summary['records'];assert len(rows)==265 and len(records)==53
products={r['supplierCode']:json.loads((P/r['productEvidence']).read_text()) for r in records};grouped=collections.defaultdict(list)
for row in rows:
 ref,mpn,sku=row['Designator'],row['Manufacturer Part'],row['LCSC Part #'];assert ss[ref]['manufacturer_part_number']==mpn;assert sku in ss[ref].get('supplier_part_numbers',{}).get('jlcpcb',[]) or overlay['supplierMappings'][mpn]['lcsc']==sku;grouped[sku].append((ref,mpn))
def verify(prods):
 for r in records:
  sku=r['supplierCode'];q=prods[sku];assert q['@type']=='Product' and q['sku']==sku and q['mpn']==r['expectedMpn']==r['catalogueMpn'];assert r['literalMpnEqual'] is True and r['state']=='matched';assert {m for _,m in grouped[sku]}=={q['mpn']};assert sorted(ref for ref,_ in grouped[sku])==sorted(r['references']);assert q['brand']==r['catalogueBrand'];assert [v.get('value') for v in q.get('additionalProperty',[]) if v.get('name')=='Package']==r['cataloguePackage'];assert r['factoryAcceptance'] is False and r['availabilityGuaranteed'] is False
verify(products)
for r in records:assert H((P/r['productEvidence']).read_bytes())==r['productEvidenceSha256']
controls=[]
for name in ['wrong-SKU','wrong-MPN','case-only-MPN']:
 q=copy.deepcopy(products);sku=next(iter(q));q[sku]['sku' if name=='wrong-SKU' else 'mpn']='C_WRONG' if name=='wrong-SKU' else ('WRONG' if name=='wrong-MPN' else q[sku]['mpn'].swapcase())
 try:verify(q)
 except AssertionError:controls.append({'mutation':name,'rejected':True})
 else:raise AssertionError('control accepted')
out={'passed':True,'nativeSha256':H(raw),'bomSha256':H(bomraw),'catalogueSummarySha256':H((P/'summary.json').read_bytes()),'nativeToBomLiteralMpnReferences':265,'distinctProductSkuMpnExactMatches':53,'freshSnapshotCount':sum(r['evidenceOrigin']=='fresh public Product schema' for r in records),'retainedSnapshotCount':sum(r['evidenceOrigin']=='retained prior public snapshot' for r in records),'allProductHashesAnd55InputChecksumsVerified':True,'allBrandAndPackageSummaryValuesEqualSchemas':True,'noNormalizationUsedByPeer':True,'controls':controls,'scope':'Public catalogue identity only; not availability, counterfeit/authenticity, incoming or factory acceptance. Two selected parts retain observed zero stock. No network, native, BOM, firmware or image writes.','factoryAcceptance':False,'reviewerSha256':H(pathlib.Path(__file__).read_bytes())};(P/'recovery-peer.json').write_text(json.dumps(out,indent=2)+'\n');print('PASS literal53SKU/MPN and265native/BOM refs;3negative controls')
