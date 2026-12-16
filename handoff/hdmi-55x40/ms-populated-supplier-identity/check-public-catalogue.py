#!/usr/bin/env python3
"""Read public catalogue identities for the existing BOM; never changes a BOM or orders."""
import argparse, concurrent.futures, csv, datetime, hashlib, html, json, re
import urllib.error, urllib.request
from html.parser import HTMLParser
from pathlib import Path

class JsonScripts(HTMLParser):
    def __init__(self):
        super().__init__(); self.on=False; self.current=[]; self.blocks=[]
    def handle_starttag(self, tag, attrs):
        if tag=='script' and dict(attrs).get('type')=='application/ld+json':
            self.on=True; self.current=[]
    def handle_data(self, data):
        if self.on: self.current.append(data)
    def handle_endtag(self, tag):
        if tag=='script' and self.on:
            self.blocks.append(''.join(self.current)); self.on=False

def objects(value):
    if isinstance(value, list):
        for x in value: yield from objects(x)
    elif isinstance(value, dict):
        yield value
        if '@graph' in value: yield from objects(value['@graph'])

def digest(b): return hashlib.sha256(b).hexdigest()
def canonical(s): return re.sub(r'\s+', '', s).casefold()

def main():
    p=argparse.ArgumentParser(); p.add_argument('--bom', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--prior-evidence', type=Path, required=True)
    a=p.parse_args(); a.output.mkdir(parents=True, exist_ok=True)
    rows=list(csv.DictReader(a.bom.open())); grouped={}
    for r in rows:
        code=r['LCSC Part #']; assert re.fullmatch(r'C[0-9]+',code), code
        x=grouped.setdefault(code, {'references':[], 'expectedMpns':set()})
        x['references'].append(r['Designator']); x['expectedMpns'].add(r['Manufacturer Part'])
    assert all(len(x['expectedMpns'])==1 for x in grouped.values())
    prior=json.loads((a.prior_evidence/'catalogue-evidence.json').read_text())
    reused={x['lcsc']:x for x in prior['facts']}

    def check(code):
        g=grouped[code]; expected=next(iter(g['expectedMpns']))
        r={'supplierCode':code,'expectedMpn':expected,'references':sorted(g['references']),
           'url':'https://www.lcsc.com/product-detail/'+code+'.html',
           'factoryAcceptance':False,'availabilityGuaranteed':False}
        try:
            if code in reused:
                fact=reused[code]; b=(a.prior_evidence/fact['productEvidence']).read_bytes()
                assert digest(b)==fact['productEvidenceSha256']
                product=json.loads(b); r['evidenceOrigin']='retained prior public snapshot'
                r['observedAtUtc']=prior['recordedAtUtc']; r['publicHtmlRetained']=False
                r['publicHtmlSha256']=fact['publicHtmlSha256']
            else:
                request=urllib.request.Request(r['url'],headers={'User-Agent':'HDMI55x40-BOM-identity-review/1.0'})
                with urllib.request.urlopen(request,timeout=30) as response:
                    page=response.read(8*1024*1024+1); r['finalUrl']=response.url
                assert len(page)<=8*1024*1024, 'public page exceeds bounded read'
                parser=JsonScripts(); parser.feed(page.decode('utf-8',errors='replace'))
                products=[]
                for block in parser.blocks:
                    try:
                        products += [x for x in objects(json.loads(html.unescape(block)))
                                     if x.get('@type')=='Product' and x.get('sku')==code]
                    except json.JSONDecodeError: pass
                assert len(products)==1, 'expected one matching public Product schema'
                product=products[0]; b=(json.dumps(product,indent=2,ensure_ascii=False)+'\n').encode()
                r['evidenceOrigin']='fresh public Product schema'
                r['observedAtUtc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
                r['publicHtmlRetained']=False; r['publicHtmlSha256']=digest(page)
                r['publicHtmlBytes']=len(page)
            assert product.get('sku')==code
            (a.output/(code+'-product.json')).write_bytes(b)
            r.update({'productEvidence':code+'-product.json','productEvidenceSha256':digest(b),
                      'catalogueMpn':product.get('mpn'),'catalogueBrand':product.get('brand'),
                      'cataloguePackage':[x.get('value') for x in product.get('additionalProperty',[])
                                          if x.get('name')=='Package']})
            actual=product.get('mpn',''); r['literalMpnEqual']=actual==expected
            r['whitespaceCaseOnlyEqual']=canonical(actual)==canonical(expected)
            r['state']='matched' if r['whitespaceCaseOnlyEqual'] else 'identity-review-required'
        except (urllib.error.URLError, TimeoutError, AssertionError, ValueError) as e:
            r['state']='unresolved'; r['error']=type(e).__name__+': '+str(e)
        return r

    results=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        for r in pool.map(check,sorted(grouped)):
            results.append(r)
            (a.output/'progress.json').write_text(json.dumps(results,indent=2,ensure_ascii=False)+'\n')
    summary={'scope':'Supplier-code to declared-MPN identity only; not authenticity, availability, procurement or assembly approval.',
             'bomSha256':digest(a.bom.read_bytes()),'populatedReferences':len(rows),
             'distinctSupplierCodes':len(grouped),'scriptSha256':digest(Path(__file__).read_bytes()),
             'states':{s:sum(r['state']==s for r in results) for s in ['matched','identity-review-required','unresolved']},
             'records':results,'sourceOrBomChanged':False,'orderPlaced':False,'vendorContacted':False}
    (a.output/'summary.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps({k:v for k,v in summary.items()if k!='records'}))
    print(json.dumps([r for r in results if r['state']!='matched'],ensure_ascii=False))

if __name__=='__main__': main()
