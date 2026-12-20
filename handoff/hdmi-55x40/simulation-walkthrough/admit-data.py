#!/usr/bin/env python3
"""Check renderer input bindings and shapes; never run a solver or infer a pass.

This verifies actual receipt bytes, native identity and finite/ordered display
arrays. Source-record metric comparison is performed when sourcePointer exists.
It is not a physical validation or a substitute for the engineering reducers.
"""
import argparse,hashlib,json,math
from pathlib import Path
from urllib.parse import urlparse,unquote

SHA='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6'
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--web',type=Path,default=Path(__file__).parent/'web');p.add_argument('--output',type=Path);a=p.parse_args();web=a.web.resolve()
H=lambda b:hashlib.sha256(b).hexdigest();load=lambda q:json.loads(q.read_bytes())
base=load(web/'data/explorer.json');coverage=load(web/'data/coverage.json');assert base['nativeSha256']==coverage['nativeSha256']==SHA and base['physicalQualified']is False
prov=load(web/'data/explorer-provenance.json')
for name,digest in prov['files'].items():assert H((web/'data'/name).read_bytes())==digest,name
rows=coverage['coverage'];incoming=coverage['cases'];bindings={};parsed={};inv=coverage.get('inventory',{});inventoryRows=[]
if inv.get('auditedNetCount'):
 assert inv.get('source')and inv.get('sourceSha256')and inv.get('coverageAccountingSource')and inv.get('coverageAccountingSha256'),'Inventory receipt bindings required'
 inventoryRows=[{'id':'native-inventory','source':inv['source'],'sourceSha256':inv['sourceSha256']},{'id':'all206-accounting','source':inv['coverageAccountingSource'],'sourceSha256':inv['coverageAccountingSha256']}]
for row in [*rows,*incoming,*inventoryRows]:
 if not row.get('source'):continue
 u=urlparse(row['source']);assert not u.scheme and not u.netloc,'Stage source receipts locally';rel=Path(unquote(u.path));assert not rel.is_absolute()and'..'not in rel.parts
 raw=(web/rel).read_bytes();assert len(raw)<20*1024**2;assert H(raw)==row['sourceSha256'],row['id']
 assert str(rel)not in bindings or bindings[str(rel)]==row['sourceSha256'];bindings[str(rel)]=row['sourceSha256']
 try:parsed[str(rel)]=json.loads(raw)
 except json.JSONDecodeError:pass
inventoryVerified=False
if inventoryRows:
 peer=parsed[inv['source']];account=parsed[inv['coverageAccountingSource']]
 assert peer['nativeSha256']==SHA and peer['physicalNetSetExact206']is True and peer['failureCount']==0 and peer['geometryChanged']is False and peer['checks']['allSourcePortsAccounted']is True
 nets=[r['net']for r in account['rows']];assert account['nativeSha256']==SHA and account['all206AssignedExactlyOnce']is True and len(nets)==len(set(nets))==inv['auditedNetCount']==206 and all(isinstance(n,str)and n for n in nets)
 from collections import Counter
 assert dict(Counter(r['group']for r in account['rows']))==account['groupCounts'];inventoryVerified=True
ids={f'{c["lane"]}-{c["corner"]}'for c in base['cases']};numericComparisons=0;declaredOnly=[];eyeBindings={};eyeMaps={};lazyCount=0
def finite(values):return isinstance(values,list)and all(isinstance(v,(int,float))and not isinstance(v,bool)and math.isfinite(v)for v in values)
for c in incoming:
 assert c['id']not in ids,'Fresh ID collides with retained case';ids.add(c['id']);assert c.get('nativeSha256',SHA)==SHA
 assert c.get('status')!='rejected'and c.get('modelStatus')!='rejected'and c.get('admissionPassed')is not False
 assert c.get('source')and c.get('sourceSha256')
 for key,v in c.get('metrics',{}).items():
  if isinstance(v,(int,float)):assert math.isfinite(v)
  if key in ('height_mV','width_UI'):assert isinstance(v,(int,float))and not isinstance(v,bool)and math.isfinite(v)
 step=c.get('step')
 if step:
  if isinstance(step,list):assert c['stepUnit']in('mV','V');xs=[r[0]for r in step];ys=[r[1]for r in step]
  else:xs=step['tPs'];ys=step['mV']
  assert finite(xs)and finite(ys)and len(xs)==len(ys)>=2 and all(b>a for a,b in zip(xs,xs[1:]))
 eye=c.get('eye')
 if c.get('eyeRef'):
  ref=c['eyeRef'];u=urlparse(ref['url']);assert not u.scheme and not u.netloc,'Stage lazy eye assets locally';rel=Path(unquote(u.path));assert not rel.is_absolute()and'..'not in rel.parts
  key=str(rel);assert key not in eyeBindings or eyeBindings[key]==ref['sha256'],'Conflicting lazy eye hashes'
  if key not in eyeMaps:
   raw=(web/rel).read_bytes();assert H(raw)==ref['sha256'],'Lazy eye digest mismatch';eyeBindings[key]=ref['sha256'];eyeMaps[key]=json.loads(raw)['cases'];assert isinstance(eyeMaps[key],dict)
  assert c['id']in eyeMaps[key],'Missing exact lazy eye case';eye=eyeMaps[key][c['id']];assert isinstance(eye.get('method'),str)and len(eye['method'])>=8;lazyCount+=1
 if eye:
  xs=eye.get('xUI',eye.get('time_ui'));ys=eye.get('prbs_mV',eye.get('traffic',[]));assert finite(xs)and len(xs)>=2 and all(b>a for a,b in zip(xs,xs[1:]));assert ys and all(finite(y)and len(y)==len(xs)for y in ys)
  if eye.get('high_mV')or eye.get('low_mV'):
   es=eye['envelopeXUI'];assert finite(es)and len(es)>=2 and all(b>a for a,b in zip(es,es[1:]))
   for key in ('high_mV','low_mV'):
    if key in eye:assert finite(eye[key])and len(eye[key])==len(es)
  if eye.get('guide'):
   g=eye['guide'];assert g['kind']in('diamond','rectangle');assert all(isinstance(g[k],(int,float))and math.isfinite(g[k])for k in('xMinUI','xMaxUI','yLow_mV','yHigh_mV'));assert g['xMinUI']<g['xMaxUI']and g['yLow_mV']<g['yHigh_mV']
 if c.get('sourcePointer'):
  value=parsed[c['source']]
  for token in c['sourcePointer'].strip('/').split('/'):
   token=token.replace('~1','/').replace('~0','~');value=value[int(token)]if isinstance(value,list)else value[token]
  metrics=value.get('metrics',value.get('metricsWithHdmiOnlyXT',{}));common=set(metrics)&set(c.get('metrics',{}));assert common,'No source metrics to compare'
  for key in common:
   x,y=c['metrics'][key],metrics[key]
   if isinstance(x,(int,float))and isinstance(y,(int,float)):assert math.isclose(x,y,rel_tol=1e-12,abs_tol=1e-12),(c['id'],key)
  numericComparisons+=1
 else:declaredOnly.append(c['id'])
rateStudyCases=0;rateStudyMetricComparisons=0
rateFile=web/'data/ddr-rate-study.json'
if rateFile.exists():
 study=load(rateFile);assert study['nativeSha256']==SHA and study.get('physicalQualified')is not True
 assert study['rates']==[400,600,800,1000,1200,1400,1600]and study['settings']==[60,120]and study['corners']==['strong_light','typ','weak_heavy']
 u=urlparse(study['source']['url']);rel=Path(unquote(u.path));assert not u.scheme and not u.netloc and not rel.is_absolute()and'..'not in rel.parts
 raw=(web/rel).read_bytes();assert H(raw)==study['source']['sha256'],'DDR rate receipt mismatch';source=json.loads(raw);assert source['nativeSha256']==SHA and isinstance(source.get('points'),list)and len(source['points'])==42;bindings[str(rel)]=study['source']['sha256'];keys=set()
 sourcePoints={(p['rateMTs'],p['rtOhm'],p['corner']):p for p in source['points']};assert len(sourcePoints)==42
 for point in study['points']:
  key=(point['rateMTs'],point['rtOhm'],point['corner']);assert key not in keys and key[0]in study['rates']and key[1]in study['settings']and key[2]in study['corners'];keys.add(key)
  assert isinstance(point['worstCaseId'],str)and point['worstCaseId']and isinstance(point['method'],str)and len(point['method'])>=8
  assert all(isinstance(point['metrics'][k],(int,float))and math.isfinite(point['metrics'][k])for k in('height_mV','width_UI'))
  eye=point['eye'];assert isinstance(eye['method'],str)and len(eye['method'])>=8;xs=eye['xUI'];assert finite(xs)and len(xs)>=2 and all(b>a for a,b in zip(xs,xs[1:]));assert eye['prbs_mV']and all(finite(y)and len(y)==len(xs)for y in eye['prbs_mV'])
  if eye.get('high_mV')or eye.get('low_mV'):
   es=eye['envelopeXUI'];assert finite(es)and len(es)>=2 and all(b>a for a,b in zip(es,es[1:]))
   for k in('high_mV','low_mV'):
    if k in eye:assert finite(eye[k])and len(eye[k])==len(es)
  assert key in sourcePoints
  for k in('worstCaseId','metrics','eye','method'):assert point[k]==sourcePoints[key][k],('DDR displayed point differs from source',key,k)
  rateStudyMetricComparisons+=1
 assert len(keys)==42;rateStudyCases=len(keys)
channelids={case for g in rows if g['kind']=='channel'for case in g.get('caseIds',[])}
report={'passed':True,'nativeSha256':SHA,'sourceReceiptBindings':bindings,'inventory206ReceiptVerified':inventoryVerified,'freshAdmittedCases':len(incoming),'freshChannelCasesReferenced':sum(c['id']in channelids for c in incoming),'retainedHDMICases':len(base['cases']),'coverageGroups':len(rows),'staticControlAnalyticalCases':sum(g.get('caseCount',0)for g in rows if g['kind']=='static-control'),'firmwareChecks':sum(g.get('caseCount',0)for g in rows if g['kind']=='firmware'),'sourcePointerMetricComparisons':numericComparisons,'lazyEyeAssets':eyeBindings,'lazyEyeCasesVerified':lazyCount,'derivedDDRRateReductions':rateStudyCases,'derivedDDRRateSourceMetricComparisons':rateStudyMetricComparisons,'casesWithSourceHashAndFiniteArraysOnly':declaredOnly,'scope':'Data admission only: native/actual receipt SHA-256, display shape/finiteness and explicit sourcePointer metric checks where supplied. No physical qualification, protocol pass, solver calibration or GUI rendering claim.'}
if a.output:a.output.write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
