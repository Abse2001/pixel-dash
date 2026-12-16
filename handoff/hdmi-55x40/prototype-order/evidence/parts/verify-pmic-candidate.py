"""Derive candidate-specific evidence without editing the original HTTP receipt."""
import pathlib,json,copy,hashlib,datetime,urllib.parse,re
p=pathlib.Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
raw=p/'pmic-bounded-routes.json';originalHash=H(raw.read_bytes());r=next(r for r in json.loads(raw.read_text()) if r['route']=='Mouser-carrier-alternate')
expected='TPS65217DRSLT';sku='595-'+expected

def check(r):
 try:
  assert r['httpStatus']==200 and len(r['products'])==1
  q=r['products'][0];o=q['offers']
  assert q['@type']=='Product' and q['mpn']==expected and q['sku']==sku and q['brand']=='Texas Instruments'
  assert o['@type']=='Offer' and o['availability']=='https://schema.org/InStock'
  assert type(o['inventoryLevel']) is int and o['inventoryLevel']>0
  for u in (r['url'],o['url']):
   z=urllib.parse.urlparse(u);assert z.hostname=='www.mouser.com' and z.path.rsplit('/',1)[-1]==expected
  assert r['headers']['Date'] and r['responseSha256']
  return True
 except (KeyError,AssertionError,TypeError):return False
assert check(r)
controls=[]
for label,field,value in [('wrong-R-vs-T-MPN','mpn','TPS65217DRSLR'),('wrong-R-vs-T-SKU','sku','595-TPS65217DRSLR')]:
 x=copy.deepcopy(r);x['products'][0][field]=value;assert not check(x);controls.append(dict(mutation=label,rejected=True))
x=copy.deepcopy(r);x['products'][0]['offers']['url']=x['products'][0]['offers']['url'].replace('TPS65217DRSLT','TPS65217DRSLR');assert not check(x);controls.append(dict(mutation='wrong-R-vs-T-offer-URL',rejected=True))
j=json.loads((p/'pmic-carrier-candidate.json').read_text());j['freshPublicCandidate']=copy.deepcopy(r)
j['freshPublicCandidate']['positiveExactQuantityEstablished']=True
j['freshPublicCandidate']['evaluatedExactMpn']=expected
j['freshPublicCandidate']['derivedFlagScope']='Exact candidate T MPN/SKU/Offer binding; source helper flag evaluated selected R, so original receipt remains false and unchanged.'
j['freshPublicCandidate']['originalReceiptFile']='pmic-bounded-routes.json';j['freshPublicCandidate']['originalReceiptSha256']=originalHash
j['candidateEvidenceValidation']=dict(passed=True,expectedMpn=expected,expectedSku=sku,offerUrlAndBrandBound=True,controls=controls,originalReceiptSha256=originalHash,originalReceiptUnmodified=H(raw.read_bytes())==originalHash,stockReserved=False,stockGuaranteed=False)
j['candidateLcscIdentity']=dict(mpn=expected,code='C544571',manufacturer='TI',package='VQFN-48-EP(6x6)',url='https://www.lcsc.com/product-detail/C544571.html',evidenceMethod='public primary web-page open today; exact identity table lines1260-1265',observedAtUtc=datetime.datetime.now(datetime.timezone.utc).isoformat(),directAnonymousHTTPStatus=403,inventory=None,stockConfirmed=False,notSelectedRCode='C702315',schemaBytesUnavailable=True)
(p/'pmic-carrier-candidate.json').write_text(json.dumps(j,indent=2)+'\n')
(p/'pmic-candidate-validation.json').write_text(json.dumps(j['candidateEvidenceValidation'],indent=2)+'\n')
print(json.dumps(j['candidateEvidenceValidation'],indent=2))
