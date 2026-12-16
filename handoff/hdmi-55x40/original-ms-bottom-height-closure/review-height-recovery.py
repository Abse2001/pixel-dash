import pathlib,json,gzip,hashlib,collections
R=pathlib.Path('/workspace/hdmi-baseline');P=R/'handoff/hdmi-55x40/original-ms-bottom-height-closure';H=lambda b:hashlib.sha256(b).hexdigest();C=lambda q:json.dumps(q,sort_keys=True,separators=(',',':')).encode()
for f,v in json.loads((P/'manifest.json').read_text()).items():assert H((P/f).read_bytes())==v['sha256'] and len((P/f).read_bytes())==v['bytes']
raw=gzip.decompress(pathlib.Path('/workspace/hdmi-ms-connector-paste-v1/candidate.circuit.json.gz').read_bytes());assert H(raw)=='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6';n=json.loads(raw);catraw=(R/'source/pipeline/module/native-body-catalog.json').read_bytes();cat=json.loads(catraw);facts=json.loads((P/'height-facts.json').read_text());b=json.loads((P/'actual4f-height-binding.json').read_text());assert H((P/'height-facts.json').read_bytes())==b['factsSha256'];s={q['source_component_id']:q for q in n if q['type']=='source_component'};pcb=[q for q in n if q['type']=='pcb_component' and q['layer']=='bottom'];physical={};anchors=[];new=0
for q in pcb:
 src=s[q['source_component_id']];ref=src['name'];mpn=src.get('manufacturer_part_number');profile=cat['byMpn'].get(mpn,{})
 if src['source_component_id'] in cat['archivedMetadataAnchors']:
  a=cat['archivedMetadataAnchors'][src['source_component_id']];assert H(C(src))==a['sourceComponentSha256'] and H(C(q))==a['pcbComponentSha256'];assert not any(v['type'] in ['pcb_smtpad','pcb_solder_paste'] and v.get('pcb_component_id')==q['pcb_component_id'] for v in n);anchors.append(ref);continue
 if 'heightMaxMm' in profile:height=profile['heightMaxMm']
 else:height=facts['byMpn'][mpn]['packageHeightMaxMm'];new+=1
 physical[ref]=(mpn,height,q['center'])
assert len(pcb)==152 and len(physical)==148 and len(anchors)==4 and new==69
for row in b['physicalRows']:assert physical.pop(row['ref'])==(row['mpn'],row['packageHeightMaxMm'],row['centerMm'])
assert not physical and set(anchors)=={q['ref'] for q in b['nonPhysicalMetadataAnchors']}
sourceChecks=[]
for k,v in facts['sources'].items():
 if v.get('sha256'):
  f=pathlib.Path(v['file']);assert H(f.read_bytes())==v['sha256'];sourceChecks.append(k)
maxH=max(q['packageHeightMaxMm'] for q in b['physicalRows'] if q['ref'] not in ['J1','J2']);assert maxH==.9
out={'passed':True,'nativeSha256':H(raw),'catalogueSha256':H(catraw),'heightFactsSha256':b['factsSha256'],'independentBottomRows':len(pcb),'physicalHeightBound':148,'newExactFactRows':new,'virtualAnchors':sorted(anchors),'maximumNonconnectorPackageHeightMm':maxH,'allEightLocalPrimaryFileHashesVerified':len(sourceChecks)==8,'primaryReview':'Samsung/Yageo/TDK/Murata dimensions visually reviewed; Fenghua actual0402 C0G15p/22p50V CA table visually verified. Taiyo current page explicitly binds previous exact PN. Nexperia cached manufacturer text Amax0.50 incl plating verified; local PDF403 and null binary hash preserved. Murata reference-sheet/mirror/lifecycle limits retained.','nominalRemainingBudgetMm':{'1.5mmMate':.6,'3mmMate':2.1},'matingClearanceGuaranteed':False,'physicalProbeAccessQualified':False,'factoryAcceptance':False,'nativeCatalogueSoftwareOr42PinsChanged':False,'reviewerSha256':H(pathlib.Path(__file__).read_bytes())};(P/'recovery-height-peer.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
