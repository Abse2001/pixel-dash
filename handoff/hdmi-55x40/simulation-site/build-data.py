#!/usr/bin/env python3
"""Build static dashboard data from retained evidence and optional actual fresh runs.

No numerical simulation, network request, canonical repository edit or publication.
Fresh bridge: {"nativeSha256": SHA, "runs": [...], "downloads": [...]}.
Local fresh downloads require sourcePath under this task directory and exact SHA.
"""
import argparse,datetime,hashlib,json,re,shutil,subprocess
from pathlib import Path

HERE=Path(__file__).resolve().parent
SHA='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6'
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--repo',type=Path,default=Path('/workspace/hdmi-baseline'))
p.add_argument('--fresh-json',type=Path)
p.add_argument('--published-board-url')
p.add_argument('--publication-label',default='Current project link supplied')
a=p.parse_args();base=a.repo/'handoff/hdmi-55x40/prototype-order/evidence/si-final'
H=lambda b:hashlib.sha256(b).hexdigest()
result=json.loads((base/'result.json').read_bytes());assert result['nativeSha256']==SHA
assert result['allFourGeometryAndTimingScreensExecuted'] and result['fourActual2DNominalSlices10And5umExecuted']
assert [r['lane']for r in result['rows']]==['TX0','TX1','TX2','CLK']
revision=subprocess.check_output(['git','-C',str(a.repo),'rev-parse','HEAD'],text=True).strip()
(HERE/'data').mkdir(exist_ok=True);(HERE/'downloads').mkdir(exist_ok=True)
downloads=[]
for name,target,label in [('result.json','retained-quick-si-result.json','Retained four-lane SI result'),('exact-native-binding.json','retained-native-binding.json','Exact native & 57-record binding'),('manifest.json','retained-si-manifest.json','Retained simulation file manifest')]:
 raw=(base/name).read_bytes();(HERE/'downloads'/target).write_bytes(raw);downloads.append({'label':label,'url':'downloads/'+target,'sha256':H(raw),'bytes':len(raw)})
retained={'id':'retained-quick-four-lane','title':'Retained four-lane quick regression','evidenceClass':'historical','status':'complete','revision':revision,'nativeSha256':SHA,'source':'downloads/retained-quick-si-result.json','scope':'Earlier quick regression on the same native: exact routed trace lengths and representative nominal 2D electrostatic slices at 10 / 5 µm. These results are retained evidence, not the new channel simulations.','limits':[
 'Fixed ±0.5 V projected quasi-TEM slices; not an asymmetric mixed-mode eigenvalue or full channel.',
 'Foreign metal, pads, vias and longitudinal variation omitted; finite grounded far box and nominal dielectric.',
 'Trace-only skew at Er 4.7 excludes package, via and chip timing. No receiver, cable, eye, BER or compliance pass.'
 ],'lanes':result['rows'],'metrics':[],'plots':[]}
fresh=[{'id':'new-ms7210-channel','title':'MS7210 channel model · prepared, not run','evidenceClass':'fresh','status':'pending','nativeSha256':SHA,'scope':'The numerical-engine reference is pinned. Actual MS7210 stack, source/load scenarios and output provenance are being adapted; no new numerical run receipt has been supplied.','limits':['No new waveform, eye or pass result is available.'],'metrics':[],'plots':[]}]
if a.fresh_json:
 bridge=json.loads(a.fresh_json.read_bytes());assert bridge['nativeSha256']==SHA;fresh=bridge['runs'];assert isinstance(fresh,list)
 for r in fresh:
  assert r['evidenceClass']=='fresh' and r['nativeSha256']==SHA
  assert r['status']in('pending','running','complete','stopped','failed')
  if r['status']=='pending':assert not r.get('metrics') and not r.get('plots')
  if r['status']=='complete':assert r.get('source') and r.get('revision')
 for d in bridge.get('downloads',[]):
  d=dict(d)
  if 'sourcePath'in d:
   source=Path(d.pop('sourcePath')).resolve();assert source.is_relative_to(HERE.parent.resolve()),'Fresh attachment must be inside this task directory'
   raw=source.read_bytes();assert len(raw)<8*1024*1024 and H(raw)==d['sha256']
   target=Path(d['url']);assert not target.is_absolute()and'..'not in target.parts and target.parts[0]=='downloads'
   dest=HERE/target;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(raw);d['bytes']=len(raw)
  downloads.append(d)
 for r in fresh:
  if r['status']=='complete':assert any(d['url']==r['source']for d in downloads),'Completed fresh run needs a hashed downloadable receipt'
publication=None
if a.published_board_url:
 assert a.published_board_url.startswith('https://')
 publication={'url':a.published_board_url,'label':a.publication_label}
out={'schemaVersion':1,'updatedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),'board':{'name':'MS7210 HDMI 55 × 40 mm','architecture':'AM3354 + DDR3L / MS7210 HDMI','nativeSha256':SHA,'sourceRevision':revision,'publication':publication},'reference':{'url':'https://github.com/Abse2001/rk3566-lpddr4-module/tree/9e5dd2c9f69adb79cf3d21e952516d3d6913d50c/research/all-via-020-experiment/fullsim','commit':'9e5dd2c9f69adb79cf3d21e952516d3d6913d50c','note':'Pinned numerical-engine methodology only. No RK3566, LPDDR4X or other-board results imported.'},'runs':[retained,*fresh],'downloads':downloads,'physicalTestsPerformed':False}
raw=(json.dumps(out,indent=2,ensure_ascii=False)+'\n').encode();(HERE/'data/results.json').write_bytes(raw)
print(json.dumps({'dataSha256':H(raw),'freshCompleted':sum(r['status']=='complete'for r in fresh),'historicalLanes':len(result['rows']),'downloads':len(downloads),'simulationsExecutedByBuilder':False,'published':False},indent=2))
