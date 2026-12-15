#!/usr/bin/env python3
"""Read public manufacturer typical-model data through its documented page session."""
import argparse,http.cookiejar,urllib.request,re,json,pathlib,hashlib
p=argparse.ArgumentParser();p.add_argument('output',type=pathlib.Path);p.add_argument('--part',default='CL10K106MP8NRW');p.add_argument('--temperature',type=float,default=85);a=p.parse_args();assert re.fullmatch('[A-Z0-9]+',a.part)
op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()));pageurl='https://weblib.samsungsem.com/mlcc/mlcc-ec.do?partNumber='+a.part
page=op.open(pageurl,timeout=30).read().decode();token=re.search(r'name="_csrf" value="([^"]+)"',page)[1];header=re.search(r'name="_csrf_header" value="([^"]+)"',page)[1]
payload={'graphType':'DCBias','simulationType':'CHAR','paramList':[{'partsName':a.part,'vdc':'3.432','degC':str(a.temperature)}],'modelTypeList':['P']}
request=urllib.request.Request('https://weblib.samsungsem.com/graph/mlccEcMakeGraphJson.do',data=json.dumps(payload).encode(),headers={'Content-Type':'application/json',header:token,'Referer':pageurl,'Origin':'https://weblib.samsungsem.com'})
raw=op.open(request,timeout=30).read();result=json.loads(raw);part=result['selectPartsList'][0];assert part['partsName']==a.part
a.output.mkdir(parents=True,exist_ok=True);(a.output/'manufacturer-typical-curve.json').write_bytes(raw)
receipt={'source':pageurl,'responseSha256':hashlib.sha256(raw).hexdigest(),'requestedTemperatureC':a.temperature,'returnedTemperatureC':part['degC'],'requestedHotTemperatureMatches':part['degC']==a.temperature,'dataIsTypicalNotGuaranteed':True,'physicalQualificationPassed':False}
(a.output/'retrieval-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
