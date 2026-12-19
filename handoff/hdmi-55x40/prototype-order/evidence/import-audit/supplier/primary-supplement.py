import urllib.request,urllib.error,json,pathlib,concurrent.futures,datetime,hashlib
p=pathlib.Path(__file__).resolve().parent
base='https://www.hirose.com/en/product/p/'
urls={
'Hirose-DP':base+'CL0684-4032-1-51/documents?path=%2Fapi%2Fv1%2Fproducts%2FCL0684-4032-1-51%2Fdocuments%2Fdrawing_2d%2Fcontent%3Flang%3DEN',
'Hirose-DS':base+'CL0684-4033-4-51/documents?path=%2Fapi%2Fv1%2Fproducts%2FCL0684-4033-4-51%2Fdocuments%2Fdrawing_2d%2Fcontent%3Flang%3DEN',
'Viking-exact':'https://www.viking.com.tw/en/product/ARG02BTC3601.html'}
def get(kv):
 k,u=kv;r=dict(id=k,url=u,requestedAtUtc=datetime.datetime.now(datetime.timezone.utc).isoformat())
 try:
  try:v=urllib.request.urlopen(u,timeout=25)
  except urllib.error.HTTPError as e:v=e
  b=v.read(2*1024*1024+1);r.update(httpStatus=v.code,responseBytes=len(b),responseSha256=hashlib.sha256(b).hexdigest(),responseAtUtc=datetime.datetime.now(datetime.timezone.utc).isoformat(),Date=v.headers.get('Date'),contentType=v.headers.get('Content-Type'))
  if v.code==200 and len(b)<2*1024*1024:
   fn=k+('.pdf' if b.startswith(b'%PDF') else '.html');pathlib.Path('/tmp/'+fn).write_bytes(b);r['temporaryFile']='/tmp/'+fn
 except Exception as e:r['error']=str(e)
 return r
r=list(concurrent.futures.ThreadPoolExecutor(max_workers=3).map(get,urls.items()));(p/'primary-supplement-receipts.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
