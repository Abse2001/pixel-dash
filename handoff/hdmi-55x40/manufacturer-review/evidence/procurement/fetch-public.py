"""One ordinary anonymous GET per listed public URL. No cookies, login or bypass."""
import urllib.request,urllib.error,re,json,datetime,hashlib,concurrent.futures,pathlib
out=pathlib.Path(__file__).resolve().parent
urls={
'mouser-DMN2053UW-7':'https://www.mouser.com/en/ProductDetail/Diodes-Incorporated/DMN2053UW-7?qs=bZr6mbWTK5kcXj%252BYR7cMRg%3D%3D',
'mouser-TPS3808G01DBVR':'https://www.mouser.com/en/ProductDetail/Texas-Instruments/TPS3808G01DBVR?qs=zwk82MlA57ZFbh4v6Meb8A%3D%3D',
'digikey-DMN2053UW-7':'https://www.digikey.com/en/products/detail/diodes-incorporated/DMN2053UW-7/10706892',
'digikey-TPS3808G01DBVR':'https://www.digikey.com/en/products/detail/texas-instruments/TPS3808G01DBVR/666712',
'TME-TPS3808G01DBVT':'https://www.tme.com/us/en-us/details/tps3808g01dbvt/watchdog-and-reset-circuits/texas-instruments/',
'TME-TPS3808G01DBVR':'https://www.tme.com/us/en-us/details/tps3808g01dbvr/watchdog-and-reset-circuits/texas-instruments/',
}
def fetch(kv):
 k,u=kv;r={'id':k,'url':u,'requestedAtUtc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'method':'ordinary urllib.request.urlopen anonymous GET; default headers; no cookies'}
 try:v=urllib.request.urlopen(u,timeout=20)
 except urllib.error.HTTPError as e:v=e
 except Exception as e:r['error']=str(e);return r
 b=v.read();s=b.decode(errors='replace');r.update(completedAtUtc=datetime.datetime.now(datetime.timezone.utc).isoformat(),httpStatus=v.code,responseBytes=len(b),responseSha256=hashlib.sha256(b).hexdigest(),headers={h:v.headers.get(h) for h in ('Date','Age','Last-Modified','Cache-Control','Content-Type')},title=re.findall(r'<title[^>]*>(.*?)</title>',s,re.S)[:1])
 r['mpnPresent']=all(x in s for x in k.split('-',1)[1:])
 r['inventoryExtracts']=[]
 if v.code==200:
  for pat in (r'.{0,50}in TME stock.{0,50}',r'.{0,50}In.Stock.{0,50}',r'.{0,50}Can Ship Immediately.{0,50}',r'"availability"\s*:\s*"[^"]+"',r'"inventoryLevel"\s*:\s*\d+'):
   r['inventoryExtracts'].extend(re.findall(pat,s,re.I)[:3])
 r['currentGuaranteedQuantity']=None
 return r
results=list(concurrent.futures.ThreadPoolExecutor(max_workers=6).map(fetch,urls.items()))
(out/'fresh-http-receipt.json').write_text(json.dumps(results,indent=2)+'\n')
for r in results:print(json.dumps(r))
