#!/usr/bin/env python3
"""Stage an isolated, unadopted catalogue for exactly three unchanged original passives."""
import argparse,hashlib,json,re,shutil
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
BASE_CATALOG_SHA256='c013f111b474866dafa31371aebc676e7d924693274f8b34271701afc0bc85cc'
FACTS_SHA256='f5a75c78aa4bd8250f0e861ff4c94ce314ef692226b1ff34b0a051ca3559a7d7'
p=argparse.ArgumentParser(description=__doc__);p.add_argument('output_directory',type=Path);a=p.parse_args()
if a.output_directory.exists():raise ValueError('Refusing existing stage')
sha=lambda b:hashlib.sha256(b).hexdigest();base=ROOT/'source/pipeline/module';raw=(base/'native-body-catalog.json').read_bytes();facts=(HERE/'identity-and-body-facts.json').read_bytes()
if sha(raw)!=BASE_CATALOG_SHA256 or sha(facts)!=FACTS_SHA256:raise ValueError('Frozen catalogue/fact digest mismatch')
catalog=json.loads(raw);facts=json.loads(facts);catalog['catalogueRevision']='5+UNADOPTED-original-MS-three-passive-review'
for ref in ['C_LS_CT','R_CM4_3V3_FB1','R_CM4_3V3_FB2']:
 f=facts['facts'][ref]
 if f['exactMpn']in catalog['byMpn']or f['sourceCorrectionNeeded']:raise ValueError('Unexpected profile admission')
 catalog['byMpn'][f['exactMpn']]={'bodyMaxMm':f['bodyMaxMm'],'heightMaxMm':f['heightMaxMm'],'bodyView':'Exact family manufacturer maximum, unadopted review profile','expectedSourcePinCount':2,'axisRule':{'pinNumbers':[1,2],'canonicalAxisDirection':[1,0],'axisSineTolerance':1e-6},'primarySource':{'url':f['primaryUrl'],'pdfSha256':f['primaryPdfSha256'],'pages':f['pagesVisuallyReviewed']}}
b=(json.dumps(catalog,indent=2)+'\n').encode();a.output_directory.mkdir(parents=True);(a.output_directory/'native-body-catalog.json').write_bytes(b);t=(base/'native_gate_common.py').read_text();t=re.sub(r"CATALOG_SHA256='[a-f0-9]+'","CATALOG_SHA256='"+sha(b)+"'",t);(a.output_directory/'native_gate_common.py').write_text(t);shutil.copy2(base/'audit-native-all-bodies.py',a.output_directory/'audit-native-all-bodies.py');print(json.dumps({'baseCatalogueSha256':BASE_CATALOG_SHA256,'factsSha256':FACTS_SHA256,'isolatedCatalogueSha256':sha(b),'activeCatalogueModified':False,'manufacturingApproval':False}))
