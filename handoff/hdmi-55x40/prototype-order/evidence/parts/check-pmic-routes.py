"""Bounded anonymous public GETs; stop at denied/unreadable route; no account access."""
import urllib.request,urllib.error,concurrent.futures,datetime,json,re,hashlib,pathlib
p=pathlib.Path(__file__).resolve().parent
urls={
'Arrow-exact':'https://www.arrow.com/en/products/tps65217drslr/texas-instruments',
'Avnet-public-search':'https://www.avnet.com/shop/us/search/TPS65217DRSLR',
'Farnell-public-search':'https://uk.farnell.com/search?st=TPS65217DRSLR',
'RS-public-search':'https://uk.rs-online.com/web/c/?searchTerm=TPS65217DRSLR',
'TME-public-search':'https://www.tme.com/us/en-us/katalog/?search=TPS65217DRSLR',
'TI-exact':'https://www.ti.com/product/TPS65217/part-details/TPS65217DRSLR',
'Mouser-carrier-alternate':'https://www.mouser.com/en/ProductDetail/Texas-Instruments/TPS65217DRSLT?qs=%252BrH4t%252BeVZ2Oiau1D1HzNog%3D%3D'}
def get(x):
 name,url=x;r=dict(route=name,url=url,requestedAtUtc=datetime.datetime.now(datetime.timezone.utc).isoformat(),method='ordinary anonymous HTTP GET; default urllib headers; no cookies/auth')
 try:
  try:v=urllib.request.urlopen(url,timeout=20)
  except urllib.error.HTTPError as e:v=e
  b=v.read();s=b.decode(errors='replace');r.update(httpStatus=v.code,headers={h:v.headers.get(h) for h in ('Date','Age','Cache-Control','Content-Type')},completedAtUtc=datetime.datetime.now(datetime.timezone.utc).isoformat(),responseSha256=hashlib.sha256(b).hexdigest(),responseBytes=len(b),products=[],title=re.findall(r'<title[^>]*>(.*?)</title>',s,re.S)[:1],exactMpnPresent='TPS65217DRSLR' in s)
  if v.code==200:
   for txt in re.findall(r'<script[^>]*type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',s,re.S):
    try:j=json.loads(txt)
    except ValueError:continue
    for c in j if isinstance(j,list) else [j]:
     if isinstance(c,dict) and c.get('@type')=='Product':
      z={k:c.get(k) for k in ('@type','name','mpn','sku','brand')};o=c.get('offers',{});z['offers']={k:o.get(k) for k in ('@type','availability','inventoryLevel','url')} if isinstance(o,dict) else {};r['products'].append(z)
   if name=='TI-exact':r['publicInventoryIndicators']=[q for q in ('Out of stock','Log in to view inventory','ACTIVE') if q in s]
  r['positiveExactQuantityEstablished']=any(z.get('mpn')=='TPS65217DRSLR' and isinstance(z['offers'].get('inventoryLevel'),int) and z['offers']['inventoryLevel']>0 for z in r['products'])
 except Exception as e:r['error']=str(e)
 return r
r=list(concurrent.futures.ThreadPoolExecutor(max_workers=7).map(get,urls.items()));(p/'pmic-bounded-routes.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
