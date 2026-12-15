#!/usr/bin/env python3
"""Emit engineering BOM/CPL and exact-MPN sourcing proposals; never factory approval."""
import argparse,csv,hashlib,json,re,subprocess,sys
from pathlib import Path
from urllib.parse import urlparse

def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def url(value):
 q=urlparse(value)
 if q.scheme!='https' or not q.netloc or q.username or q.password:raise ValueError('Public HTTPS source URL required')
 return value
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('manifest',type=Path);a=p.parse_args();m=json.loads(a.manifest.read_bytes());native=Path(m['native']);plan=Path(m['plan']);out=Path(m['output'])
 if digest(native)!=m['nativeSha256'] or digest(plan)!=m['planSha256']:raise ValueError('Native/plan digest mismatch')
 if m['voltage'] not in ('1.8','3.3'):raise ValueError('Explicit fitted voltage required')
 # Standalone BOM use must not silently omit authored but unplaced components.
 out.mkdir(parents=True,exist_ok=True)
 source_check=subprocess.run([sys.executable,str(Path(__file__).with_name('check-native-source-completeness.py')),str(a.manifest),str(out/'native-source-completeness.json')],capture_output=True,text=True)
 if source_check.returncode:raise ValueError('Source/physical completeness failed before assembly export: '+source_check.stdout+source_check.stderr)
 c=json.loads(native.read_bytes());recipe={x['name']:x for x in json.loads(plan.read_bytes())['parts']};sources={x['source_component_id']:x for x in c if x['type']=='source_component'};rows=[];cpl=[];details=[];missing=[];used=set()
 for pc in (x for x in c if x['type']=='pcb_component'):
  s=sources[pc['source_component_id']];name=s['name'];r=recipe.get(name,{});mpn=s.get('manufacturer_part_number','')
  if name.startswith('TP_') or r.get('part') in ('TESTPOINT','DNP_C0402') or mpn=='DNP' or pc.get('do_not_place') or (r.get('dnp') and name not in ('R_GPIO_1V8','R_GPIO_3V3')) or (name=='R_GPIO_1V8' and m['voltage']!='1.8') or (name=='R_GPIO_3V3' and m['voltage']!='3.3'):continue
  overlay=m.get('supplierMappings',{}).get(mpn);codes=s.get('supplier_part_numbers',{}).get('jlcpcb',[]);code=codes[0] if codes else '';entry={'designator':name,'exactMpn':mpn,'sourceKind':'native-supplier-code' if code else 'unresolved','factorySourcingAcceptance':False,'factoryOrientationApproved':False}
  if overlay:
   if not re.fullmatch(r'C\d+',str(overlay.get('lcsc',''))) or url(overlay['sourceUrl']).split('/')[2]!='www.lcsc.com':raise ValueError('Invalid exact-MPN catalog overlay')
   if code and code!=overlay['lcsc']:raise ValueError('Catalog overlay conflicts with native supplier code')
   code=code or overlay['lcsc'];entry.update(sourceKind='exact-MPN-catalog-overlay',sourceUrl=overlay['sourceUrl'])
  proposal=m.get('sourceDeclarations',{}).get(mpn)
  if proposal:
   used.add(mpn)
   if proposal.get('sourceKind')!='consigned-exact-MPN' or proposal.get('exactMpn')!=mpn or not proposal.get('manufacturer'):raise ValueError('Exact manufacturer/MPN consignment proposal required')
   reviews={}
   for kind in ('packageReview','orientationReview'):
    review=proposal[kind]
    if review.get('status') not in ('pending','reviewed'):raise ValueError('Explicit review status required')
    if review['status']=='reviewed':
     record=Path(review['recordPath']);expected=review['sha256']
     if not re.fullmatch('[0-9a-f]{64}',expected) or digest(record)!=expected:raise ValueError('Review record digest mismatch')
     reviews[kind]={'status':'reviewed','recordSha256':expected}
    else:reviews[kind]={'status':'pending'}
   entry.update(sourceKind='consigned-exact-MPN',manufacturer=proposal['manufacturer'],sourceUrl=url(proposal['manufacturerOrDistributorUrl']),reviews=reviews,scope='Proposal and record integrity only; availability, semantic review and factory acceptance are unverified')
  if not mpn or (not code and not proposal):missing.append(name)
  entry['supplierCode']=code;details.append(entry);rows.append([name,mpn,code,entry['sourceKind']]);cpl.append([name,pc['center']['x'],pc['center']['y'],pc['layer'],pc.get('rotation',0)])
 if used!=set(m.get('sourceDeclarations',{})):raise ValueError('Source declaration does not identify a populated exact MPN')
 out.mkdir(parents=True,exist_ok=True)
 for name,header,data in [('bom.csv',['Designator','Manufacturer Part','LCSC Part #','Engineering Source Kind'],rows),('cpl-native-orientation-review.csv',['Designator','Mid X','Mid Y','Layer','Rotation'],cpl)]:
  with (out/name).open('w',newline='') as f:w=csv.writer(f,lineterminator='\n',quoting=csv.QUOTE_ALL);w.writerow(header);w.writerows(data)
 report={'nativeSha256':m['nativeSha256'],'planSha256':m['planSha256'],'producerSha256':digest(Path(__file__)),'populatedComponents':len(rows),'missingExactSourceRefs':missing,'sourceProposals':details,'factorySourcingAcceptance':False,'factoryAssemblyFileReadiness':False,'manufacturingApproval':False,'scope':__doc__}
 (out/'assembly-sourcing-review.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='sourceProposals'},indent=2))
if __name__=='__main__':main()
