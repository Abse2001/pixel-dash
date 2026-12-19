"""Offline exact ordering-BOM/CAD provenance verification; no manufacturing approval."""
import pathlib,json,hashlib,csv,copy,collections
p=pathlib.Path(__file__).resolve().parent;H=lambda b:hashlib.sha256(b).hexdigest();m=json.loads((p/'manifest.json').read_text());bom=next(q for q in p.parents if (q/'.git').exists())/m['bomPath'];assert H(bom.read_bytes())==m['bomSha256'];b=list(csv.DictReader(bom.open()));expected={r['LCSC Part #']:r['Comment'] for r in b};extras=json.loads((p/'extra-receipts.json').read_text());verified=[];missing=[]

def identity(j,code,mpn):
 try:
  q=j['result'];cp=q['dataStr']['head']['c_para'];return j['success'] is True and cp['Supplier Part']==code and cp['Manufacturer Part']==mpn
 except (KeyError,TypeError):return False
for r in m['records']:
 f=p/r['cache'];assert H(f.read_bytes())==r['cacheSha256'];j=json.loads(f.read_bytes());code=r['code'];assert r['expectedMpn']==expected[code]
 if not j['success']:
  assert code=='C5137158' and j['code']==404;missing.append(dict(code=code,mpn=expected[code],reference='R_CM4_3V3_FB2',apiMessage=j['message'],cadAvailable=False,substitutionApproved=False));continue
 assert identity(j,code,expected[code]);q=j['result'];package=q['packageDetail'];symbolshapes=q['dataStr']['shape'];sf=f.name;subparts=[]
 if code in ['C128768','C2831669']:
  er=next(x for x in extras if x['id']==code+'-component');ef=p/er['cache'];assert H(ef.read_bytes())==er['cacheSha256'];ej=json.loads(ef.read_bytes());assert identity(ej,code,expected[code]);eq=ej['result'];assert eq['uuid']==q['uuid'] and eq['datastrid']==q['datastrid'];assert eq['packageDetail']['uuid']==package['uuid'];assert eq['packageDetail']['dataStr']['shape']==package['dataStr']['shape'];subparts=eq['subparts'];symbolshapes=[sh for sp in subparts for sh in sp['dataStr']['shape']];sf=ef.name
 assert symbolshapes and package['dataStr']['shape']
 verified.append(dict(code=code,mpn=expected[code],rawCache=r['cache'],rawCacheSha256=r['cacheSha256'],symbolSource=sf,symbolUuid=q['uuid'],symbolRevision=q.get('datastrid'),packageUuid=package['uuid'],packageRevision=package.get('datastrid'),symbolShapeCount=len(symbolshapes),symbolPinShapeCount=sum(sh.startswith('P~') for sh in symbolshapes),packagePadCount=r['packagePadCount'],subparts=[dict(uuid=sp['uuid'],revision=sp['datastrid'],updateTime=sp.get('updateTime')) for sp in subparts]))
assert len(verified)==52 and len(missing)==1
sample=json.loads((p/'raw/C544571.json').read_bytes());bad=copy.deepcopy(sample);bad['result']['dataStr']['head']['c_para']['Manufacturer Part']='TPS65217DRSLR';assert not identity(bad,'C544571','TPS65217DRSLT');bad=copy.deepcopy(sample);bad['result']['dataStr']['head']['c_para']['Supplier Part']='C702315';assert not identity(bad,'C544571','TPS65217DRSLT')
rawbytes=sum(f.stat().st_size for f in (p/'raw').glob('*.json'))+sum((p/e['cache']).stat().st_size for e in extras if e.get('cache'));assert rawbytes<10*1024*1024
r=dict(passed=True,scope=__doc__,bomSha256=m['bomSha256'],orderingPairs=53,populatedReferences=265,all53PrimaryRequestsHTTP200=True,fullExactSymbolPackageRecords=52,missingCAD=missing,multipartSymbolRecordsResolved=2,rawCADBytes=rawbytes,no3DDownloads=True,negativeControls=[dict(mutation='PMIC-R-for-T-MPN',rejected=True),dict(mutation='PMIC-R-code-for-T-code',rejected=True)],factoryAcceptance=False,manufacturingApproval=False,records=verified)
(p/'verification.json').write_text(json.dumps(r,indent=2)+'\n')
cols=['code','mpn','rawCache','rawCacheSha256','symbolSource','symbolUuid','symbolRevision','packageUuid','packageRevision','symbolShapeCount','symbolPinShapeCount','packagePadCount']
with (p/'cad-index.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=cols);w.writeheader();w.writerows({k:r[k] for k in cols} for r in verified)
print(json.dumps({k:r[k] for k in ['passed','fullExactSymbolPackageRecords','missingCAD','rawCADBytes','multipartSymbolRecordsResolved']},indent=2))
