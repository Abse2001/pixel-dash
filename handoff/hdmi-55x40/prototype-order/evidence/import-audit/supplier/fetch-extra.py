import urllib.request,urllib.error,concurrent.futures,json,pathlib,datetime,hashlib
p=pathlib.Path(__file__).resolve().parent
urls={}
for code in ['C128768','C2831669']:
 j=json.loads((p/'raw'/f'{code}.json').read_text());uid=j['result']['uuid'];urls[code+'-component']='https://easyeda.com/api/components/'+uid
urls['C5137158-svg']='https://easyeda.com/api/products/C5137158/svgs'
def get(kv):
 k,u=kv;r=dict(id=k,url=u,requestedAtUtc=datetime.datetime.now(datetime.timezone.utc).isoformat())
 try:
  req=urllib.request.Request(u,headers={'Accept':'application/json','Referer':'https://easyeda.com/','User-Agent':'HDMI-CAD-audit/1.0'})
  try:v=urllib.request.urlopen(req,timeout=20)
  except urllib.error.HTTPError as e:v=e
  b=v.read(2*1024*1024+1);r.update(httpStatus=v.code,responseBytes=len(b),responseAtUtc=datetime.datetime.now(datetime.timezone.utc).isoformat(),responseSha256=hashlib.sha256(b).hexdigest(),headers={x:v.headers.get(x) for x in ['Date','Content-Type']})
  if v.code==200 and len(b)<2*1024*1024:
   j=json.loads(b);raw=json.dumps(j,separators=(',',':'),ensure_ascii=False).encode();f=p/(k+'.json');f.write_bytes(raw);r.update(cache=f.name,cacheSha256=hashlib.sha256(raw).hexdigest(),rootKeys=list(j));r['apiSuccess']=j.get('success');r['apiCode']=j.get('code');print(k,str({x:y for x,y in j.items() if x!='result'})[:300],list(j.get('result',{}))[:15],flush=True)
 except Exception as e:r['error']=str(e)
 return r
rs=list(concurrent.futures.ThreadPoolExecutor(max_workers=3).map(get,urls.items()));(p/'extra-receipts.json').write_text(json.dumps(rs,indent=2)+'\n');print(json.dumps(rs,indent=2))
