"""Public EasyEDA CAD metadata cache; exact ordering BOM; no model/3D downloads."""
import csv,pathlib,json,urllib.request,urllib.error,concurrent.futures,datetime,hashlib,threading,os
p=pathlib.Path(__file__).resolve().parent;repo=pathlib.Path('/workspace/hdmi-baseline');bom=repo/'handoff/hdmi-55x40/prototype-order/single-board/BOM.csv';H=lambda b:hashlib.sha256(b).hexdigest()
rows=list(csv.DictReader(bom.open()));assert len(rows)==53
pairs={r['LCSC Part #']:(r['Comment'],r['Designator'].split(',')) for r in rows};assert len(pairs)==53 and sum(len(v[1]) for v in pairs.values())==265
lock=threading.Lock();total=sum(f.stat().st_size for f in (p/'raw').glob('*.json'));limit=10*1024*1024

def summarize(code,j,receipt):
 q=j.get('result')or{};d=q.get('dataStr')or{};pack=q.get('packageDetail')or{};pd=pack.get('dataStr')or{};cp=d.get('head',{}).get('c_para',{});mpn,refs=pairs[code];r=dict(receipt);r.update(code=code,expectedMpn=mpn,references=refs,cache='raw/'+code+'.json',cacheSha256=H((p/'raw'/f'{code}.json').read_bytes()),cacheBytes=(p/'raw'/f'{code}.json').stat().st_size,apiSuccess=j.get('success'),apiCode=j.get('code'),symbolUuid=q.get('uuid'),symbolRevision=q.get('datastrid'),symbolUpdateTime=q.get('updateTime'),symbolUpdatedAt=q.get('updated_at'),symbolEditorVersion=d.get('head',{}).get('editorVersion'),symbolTitle=q.get('title'),packageUuid=pack.get('uuid'),packageRevision=pack.get('datastrid'),packageUpdateTime=pack.get('updateTime'),packageEditorVersion=pd.get('head',{}).get('editorVersion'),packageTitle=pack.get('title'),CADManufacturerPart=cp.get('Manufacturer Part'),CADSupplierPart=cp.get('Supplier Part'),lcsc=q.get('lcsc'),szlcsc=q.get('szlcsc'),symbolShapeCount=len(d.get('shape',[])),packageShapeCount=len(pd.get('shape',[])),packagePadCount=sum(s.startswith('PAD~') for s in pd.get('shape',[])),symbolPinCount=sum(s.startswith('P~') for s in d.get('shape',[])),literalMpnMatch=cp.get('Manufacturer Part')==mpn,literalSupplierCodeMatch=cp.get('Supplier Part')==code)
 r['completeSymbolAndPackage']=bool(d.get('shape')and pd.get('shape'));return r

def get(code):
 global total
 f=p/'raw'/f'{code}.json';rf=p/f'{code}-receipt.json'
 if f.exists() and rf.exists():return summarize(code,json.loads(f.read_bytes()),json.loads(rf.read_text()))
 u='https://easyeda.com/api/products/'+code+'/components';receipt=dict(url=u,requestedAtUtc=datetime.datetime.now(datetime.timezone.utc).isoformat(),requestHeaders={'Accept':'application/json','Referer':'https://easyeda.com/','User-Agent':'HDMI-CAD-audit/1.0'})
 try:
  req=urllib.request.Request(u,headers=receipt['requestHeaders'])
  try:v=urllib.request.urlopen(req,timeout=25)
  except urllib.error.HTTPError as e:v=e
  b=v.read(2*1024*1024+1);receipt.update(responseAtUtc=datetime.datetime.now(datetime.timezone.utc).isoformat(),httpStatus=v.code,headers={k:v.headers.get(k) for k in ('Date','Age','Content-Type','ETag','Last-Modified')},responseBytes=len(b),responseSha256=H(b))
  if v.code!=200:raise ValueError('HTTP'+str(v.code))
  if len(b)>2*1024*1024:raise ValueError('response size guard')
  j=json.loads(b);raw=json.dumps(j,separators=(',',':'),ensure_ascii=False).encode()
  with lock:
   if total+len(raw)>limit:raise ValueError('10MiB raw-cache guard')
   total+=len(raw)
  tmp=f.with_suffix('.tmp');tmp.write_bytes(raw);os.replace(tmp,f);rf.write_text(json.dumps(receipt,indent=2)+'\n');r=summarize(code,j,receipt)
 except Exception as e:r=dict(receipt,code=code,expectedMpn=pairs[code][0],error=str(e),completeSymbolAndPackage=False);rf.write_text(json.dumps(r,indent=2)+'\n')
 with lock:print(json.dumps({k:r.get(k) for k in ('code','httpStatus','packagePadCount','literalMpnMatch','literalSupplierCodeMatch','error')}),flush=True)
 return r
# Prioritize complex/placement-sensitive parts for consumers.
priority=['C128768','C2831669','C2914249','C544571','C531031','C2938871','C86092']
codes=[x for x in priority if x in pairs]+[x for x in pairs if x not in priority]
res=list(concurrent.futures.ThreadPoolExecutor(max_workers=3).map(get,codes));res=sorted(res,key=lambda r:r['code'])
manifest=dict(scope=__doc__,sourceAttribution='JLCEDA/EasyEDA Official Library (where supplied records indicate official origin); public origin, not manufacturer approval',sourceLinks=['https://lceda.cn/','https://easyeda.com/'],endpoint='https://easyeda.com/api/products/{code}/components',APISupport='Public legacy endpoint used by established easyeda2kicad client; no authenticated ProAPI, no official stability contract asserted',clientReference='https://github.com/uPesy/easyeda2kicad.py/blob/master/easyeda2kicad/easyeda/easyeda_api.py',bomPath=str(bom.relative_to(repo)),bomSha256=H(bom.read_bytes()),pairs=53,populatedReferences=265,recordCount=len(res),rawCacheBytes=sum(f.stat().st_size for f in (p/'raw').glob('*.json')),complete=sum(r['completeSymbolAndPackage'] for r in res),literalMpnMatches=sum(r.get('literalMpnMatch',False) for r in res),literalCodeMatches=sum(r.get('literalSupplierCodeMatch',False) for r in res),records=res,no3DDownloads=True,noUploadLoginQuoteOrder=True,recordsAreFactoryAcceptance=False)
(p/'manifest.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n');print('SUMMARY '+json.dumps({k:manifest[k] for k in ('complete','literalMpnMatches','literalCodeMatches','rawCacheBytes')}))
