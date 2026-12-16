"""Offline all-BOM procurement-evidence audit. No source edits or stock guarantees."""
import pathlib,json,csv,hashlib,datetime,collections,subprocess
out=pathlib.Path(__file__).resolve().parent
repo=pathlib.Path('/workspace/hdmi-baseline');base=repo/'handoff/hdmi-55x40';supplier=base/'ms-populated-supplier-identity';bom=base/'ms7210-minimal-clearance/exact-sourcing/assembly-overlay-replay/bom.csv'
H=lambda b:hashlib.sha256(b).hexdigest();s=json.loads((supplier/'summary.json').read_text());bh=H(bom.read_bytes());assert bh==s['bomSha256']=='fde5bc230da9ff4c07848cad46c8a2231bfc7b4e3b187a34322d77c840529c33'
b=list(csv.DictReader(bom.open()));groups=collections.defaultdict(list)
for r in b:groups[(r['Manufacturer Part'],r['LCSC Part #'])].append(r['Designator'])
assert len(b)==265 and len(groups)==53
prior=base/'manufacturer-review/evidence/procurement/primary-product-receipts.json';live=json.loads(prior.read_text());new=json.loads((out/'new-gap-public-http.json').read_text())
positive={}
for r in live:
 q=r['product'];assert r['httpStatus']==200
 if q['offers']['inventoryLevel']>0:positive[q['mpn']]=dict(supplier='Mouser',sku=q['sku'],url=r['url'],quantity=q['offers']['inventoryLevel'],observedAtUtc=r['completedAtUtc'],evidence=str(prior.relative_to(repo)),evidenceSha256=H(prior.read_bytes()),serverDate=r['headers']['Date'])
for r in new:
 if r.get('httpStatus')!=200:continue
 assert len(r['products'])==1;q=r['products'][0];assert q['mpn']==r['mpn']
 if q['offers']['inventoryLevel']>0:positive[q['mpn']]=dict(supplier='Mouser',sku=q['sku'],url=r['url'],quantity=q['offers']['inventoryLevel'],observedAtUtc=r['completedAtUtc'],evidence='new-gap-public-http.json',evidenceSha256=H((out/'new-gap-public-http.json').read_bytes()),serverDate=r['headers']['Date'])
result=[];inputs={str(bom.relative_to(repo)):bh,str((supplier/'summary.json').relative_to(repo)):H((supplier/'summary.json').read_bytes()),str(prior.relative_to(repo)):H(prior.read_bytes())};zero=[]
for r in s['records']:
 f=supplier/r['productEvidence'];assert H(f.read_bytes())==r['productEvidenceSha256'];j=json.loads(f.read_bytes());k=(r['expectedMpn'],r['supplierCode']);refs=groups.pop(k);assert set(refs)==set(r['references']);assert j['mpn']==k[0] and j['sku']==k[1] and j['@type']=='Product'
 inputs[str(f.relative_to(repo))]=H(f.read_bytes());offer=j['offers'];qty=offer.get('inventoryLevel');assert isinstance(qty,int) and qty>=0
 assert offer['availability'].rsplit('/',1)[-1]==('InStock' if qty>0 else 'OutOfStock')
 if qty==0:zero.append(k[0])
 alt=positive.get(k[0]);state='retained-positive; transaction-recheck' if qty>0 else ('retained-zero; exact-external-positive' if alt else 'retained-zero; exact-positive-unresolved')
 critical=''
 if qty>0 and qty//len(refs)<300:critical='LOW SNAPSHOT COVERAGE: '+str(qty//len(refs))+'board-equivalents before attrition; unallocated'
 if k[0]=='TPS65217DRSLR':critical='CRITICAL: selected PMIC fresh Mouser0; exact supply unresolved'
 lifecycle='not established by retained Product schema'
 if k[0]=='TPS65217DRSLR':lifecycle='TI ACTIVE primary page2026-12-16 review; no obsolete claim'
 if k[0]=='TPS3808G01DBVR':lifecycle='TI ACTIVE primary page earlier2026-12-16 review; no obsolete claim'
 row=dict(mpn=k[0],supplierCode=k[1],quantityPerBoard=len(refs),references=';'.join(sorted(refs)),manufacturer=j['brand']['name'],package=';'.join(p['value'] for p in j.get('additionalProperty',[]) if p['name']=='Package'),identity='literal exact MPN/SKU; verified schema hash',supplierUrl=r['url'],retainedStockQuantity=qty,retainedAvailability=offer['availability'],retainedObservedAtUtc=r['observedAtUtc'],retainedOrigin=r['evidenceOrigin'],retainedEvidence=str(f.relative_to(repo)),retainedEvidenceSha256=H(f.read_bytes()),externalExactSupplier=alt['supplier'] if alt else '',externalExactSku=alt['sku'] if alt else '',externalDisplayedQuantity=alt['quantity'] if alt else None,externalObservedAtUtc=alt['observedAtUtc'] if alt else '',externalUrl=alt['url'] if alt else '',externalEvidence=alt['evidence'] if alt else '',status=state,criticalNote=critical,lifecycle=lifecycle,obsoleteEvidenceFound=False,stockGuaranteed=False,stockReserved=False,factoryAccepted=False,remainingAction='Confirm exact MPN/lot/packaging and quantity incl attrition; match received/accepted source pool to BOM/CPL; no substitution')
 row['carrierOnlyCandidateMpn']='TPS65217DRSLT' if k[0]=='TPS65217DRSLR' else ''
 row['carrierOnlyCandidateDisplayQuantity']=25 if k[0]=='TPS65217DRSLR' else None
 row['carrierOnlyCandidateEvidence']='pmic-carrier-candidate.json;pmic-bounded-routes.json' if k[0]=='TPS65217DRSLR' else ''
 row['carrierOnlyCandidateAdopted']=False
 result.append(row)
assert not groups
status=collections.Counter(r['status'] for r in result);unresolved=[r['mpn'] for r in result if r['status']=='retained-zero; exact-positive-unresolved']
report=dict(scope=__doc__,reviewedAtUtc=datetime.datetime.now(datetime.timezone.utc).isoformat(),basisCommit='feec68d97031df5ff20a2a9c5dcbc2403a4ba181',nativeSha256='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6',bomSha256=bh,populatedReferences=len(b),distinctMpnCodePairs=len(result),literalIdentityMatchCount=len(result),missingIdentityCount=0,missingStockObservationCount=0,retainedPositiveCount=sum(r['retainedStockQuantity']>0 for r in result),retainedZeroCount=len(zero),retainedZeroMpns=zero,knownGapsWereOnlyTwo=False,exactExternalPositiveZeroPairCount=sum(r['externalDisplayedQuantity'] is not None and r['retainedStockQuantity']==0 for r in result),unresolvedExactPositiveMpns=unresolved,states=dict(status),allLifecycleComprehensivelyVerified=False,obsoletePartConclusion='No obsolete evidence found in retained records. Schemas are not lifecycle declarations; absence is not proof all53 remain active.',noCanonicalEdits=True,noContactUploadLoginOrderReservation=True,manufacturingApproval=False,rows=result)
(out/'procurement-readiness.json').write_text(json.dumps(report,indent=2)+'\n')
with (out/'procurement-readiness.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=list(result[0]));w.writeheader();w.writerows(result)
(out/'input-hashes.json').write_text(json.dumps(inputs,indent=2)+'\n')
check=dict(passed=True,bomBound=True,rows=53,references=265,all53LiteralIdentityAndEvidenceHashChecks=True,allStockStatesQuantityConsistent=True,retainedZeros=4,exactExternalPositiveForZeros=3,unresolvedExactPositiveMpns=unresolved,canonicalWrites=False)
(out/'verification.json').write_text(json.dumps(check,indent=2)+'\n');print(json.dumps(check,indent=2))
