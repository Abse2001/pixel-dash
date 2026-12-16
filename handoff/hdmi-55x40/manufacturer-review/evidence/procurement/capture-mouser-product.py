"""Read two exact public product pages; retain identity/inventory fields only."""
import urllib.request,json,re,datetime,hashlib,pathlib
root=pathlib.Path(__file__).resolve().parent
prior=json.loads((root/'fresh-http-receipt.json').read_text())
out=[]
for row in prior:
 if row['httpStatus']!=200:continue
 url=row['url'];t=datetime.datetime.now(datetime.timezone.utc).isoformat()
 v=urllib.request.urlopen(url,timeout=20);b=v.read();s=b.decode();found=[]
 for p in re.findall(r'<script[^>]*type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',s,re.S):
  try:j=json.loads(p)
  except ValueError:continue
  candidates=j if isinstance(j,list) else [j]
  for c in candidates:
   if c.get('@type')=='Product':
    offers=c.get('offers',{})
    found.append({k:c.get(k) for k in ('@type','name','mpn','sku','brand')})
    found[-1]['offers']={k:offers.get(k) for k in ('@type','availability','inventoryLevel','url')}
 mpn=row['id'].split('-',1)[1]
 assert len(found)==1 and found[0]['mpn']==mpn
 r=dict(id=row['id'],url=url,requestedAtUtc=t,completedAtUtc=datetime.datetime.now(datetime.timezone.utc).isoformat(),httpStatus=v.status,headers={h:v.headers.get(h) for h in ('Date','Age','Cache-Control','Content-Type')},responseBytes=len(b),responseSha256=hashlib.sha256(b).hexdigest(),product=found[0],method='ordinary anonymous HTTP GET; default urllib headers; no cookies/authentication',reserved=False,currentGuaranteedQuantity=None)
 out.append(r);print(json.dumps(r))
(root/'primary-product-receipts.json').write_text(json.dumps(out,indent=2)+'\n')
