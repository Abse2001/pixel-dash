#!/usr/bin/env python3
import gzip,json,sys,time
from pathlib import Path
from shapely.strtree import STRtree
from via_diagnostic_geometry import model,SHA
src=Path(sys.argv[1]);dst=Path(sys.argv[2]);out=Path(sys.argv[3]);raw0=gzip.decompress((src/'native-floorplan.circuit.json.gz').read_bytes());raw=gzip.decompress((dst/'native-floorplan.circuit.json.gz').read_bytes());old,_=model(json.loads(raw0));new,_=model(json.loads(raw));nets={'GND','SYSBOOT5'}
def graph(obs):
 obs=[o for o in obs if o['net'] in nets];parent=list(range(len(obs)))
 def root(i):
  while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
  return i
 def union(i,j):
  a,b=root(i),root(j)
  if a!=b:parent[a]=b
 by={}
 for i,o in enumerate(obs):by.setdefault((o['net'],o['layer']),[]).append(i)
 for ids in by.values():
  tree=STRtree([obs[i]['geometry'] for i in ids])
  for local,i in enumerate(ids):
   for k in tree.query(obs[i]['geometry']):
    j=ids[int(k)]
    if j>i and obs[i]['core'].distance(obs[j]['core'])<=obs[i]['radius']+obs[j]['radius']+1e-8:union(i,j)
 via={}
 for i,o in enumerate(obs):
  if o['kind']=='via':
   if o['id'] in via:union(i,via[o['id']])
   else:via[o['id']]=i
 return obs,root
before,br=graph(old);after,ar=graph(new);bykey={(o['id'],o['layer'],o['segment']):i for i,o in enumerate(after)};result=[]
for vid in ['m_via_813','m_via_817','m_via_870','m_via_935']:
 vs=[o for o in before if o['id']==vid];av=next(i for i,o in enumerate(after) if o['id']==vid);attachments=[]
 for i,o in enumerate(before):
  if o['id']==vid:continue
  if any(o['net']==v['net'] and o['layer']==v['layer'] and o['core'].distance(v['core'])<=o['radius']+v['radius']+1e-8 for v in vs):
   j=bykey[o['id'],o['layer'],o['segment']];attachments.append(dict(id=o['id'],kind=o['kind'],layer=o['layer'],segment=o['segment'],stillConnectedToMovedVia=ar(j)==ar(av)))
 result.append(dict(via=vid,oldAttachments=attachments,allOldAttachmentsStillConnected=all(a['stillConnectedToMovedVia'] for a in attachments)))
report=dict(beforeSha256=SHA(raw0),afterSha256=SHA(raw),geometryHelperSha256=SHA((Path(__file__).parent/'via_diagnostic_geometry.py').read_bytes()),method='Exact core-distance same-net 2D contacts, via ID joins layers; no graph net-label union',vias=result,allOldAttachmentsStillConnected=all(r['allOldAttachmentsStillConnected'] for r in result),physicalQualification=False)
out.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
