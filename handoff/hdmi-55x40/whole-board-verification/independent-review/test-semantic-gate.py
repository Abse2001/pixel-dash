"""Tiny resistive-DC/graph/source-plan gate controls; no channel/field solve."""
from pathlib import Path
import json,math,re,hashlib,copy,collections
import numpy as np
P=Path(__file__).parent;S=Path('/workspace/hdmi-wholeboard-si');H=lambda b:hashlib.sha256(b).hexdigest()
def analyze(lines,plan,result,dc_compare=False):
 adj=collections.defaultdict(set);nodes=set();starts={};ends={};sources={};res=[];ideal=[]
 for ln in lines:
  f=ln.split()
  if not f:continue
  tag=f[0];kind=tag[0].upper()
  if kind not in 'RLCV'and tag!='XLINE':continue
  a,b=f[1:3];nodes.update(n for n in [a,b]if n!='0')
  if tag.startswith('Rdrv'):starts[tag[4:]]=b
  if tag.startswith('Crx'):ends[tag[3:]]=a
  if kind=='V':
   vals=re.search(r'PWL\((.*)\)',ln).group(1).split();sources[tag[4:]]={'node':a,'amp':float(vals[-1]),'timeTokens':vals[:-1]}
  if kind in 'RL'or tag=='XLINE':
   if a!='0'and b!='0':adj[a].add(b);adj[b].add(a)
   if kind=='R':res.append((a,b,float(f[3])))
   else:ideal.append((a,b))
 reasons=[];expect={str(i)for i in range(len(plan['nets']))}
 if set(starts)!=expect or set(ends)!=expect or set(sources)!=expect:reasons.append('missing-or-extra-source/probe')
 for i in expect:
  want=plan['io']['v']*(-1 if int(i) else 1)
  if i not in sources or sources[i]['amp']!=want:reasons.append('source-sign-or-amplitude-not-planned')
 if len(sources)==2 and sources['0']['timeTokens']!=sources['1']['timeTokens']:reasons.append('differential-timing-not-matched')
 seen=set();paths={}
 for i,start in starts.items():
  q=[start];reach={start}
  while q:
   for n in adj[q.pop()]:
    if n not in reach:reach.add(n);q.append(n)
  seen|=reach;paths[i]=ends.get(i)in reach
 if not all(paths.values()):reasons.append('receiver-outside-source-conductor-component')
 # Includes nodes exposed ONLY by a capacitor: those can represent lost model spurs.
 if nodes-seen:reasons.append('modeled-load-or-metal-node-outside-all-source-components')
 peak=max(abs(result['metrics']['minimumStepV']),abs(result['metrics']['maximumStepV']))
 if not math.isfinite(peak)or peak==0:reasons.append('zero-or-nonfinite-excited-response')
 dc=None
 if dc_compare and not reasons:
  # IdealDC collapse of inductor/distributedwire edges. This reference neglects
  # small line series loss and is scoped to the unloadedSD positive control.
  parent={n:n for n in nodes|{'0'}}
  def find(n):
   while parent[n]!=n:parent[n]=parent[parent[n]];n=parent[n]
   return n
  for a,b in ideal:parent[find(a)]=find(b)
  fixed={find('0'):0.};fixed.update({find(s['node']):s['amp']for s in sources.values()});unknown=sorted({find(n)for n in nodes}-fixed.keys());idx={n:i for i,n in enumerate(unknown)};A=np.zeros((len(idx),len(idx)));rhs=np.zeros(len(idx))
  for a,b,r in res:
   a,b=find(a),find(b)
   if a==b:continue
   for n,m in [(a,b),(b,a)]:
    if n in idx:
     A[idx[n],idx[n]]+=1/r
     if m in idx:A[idx[n],idx[m]]-=1/r
     else:rhs[idx[n]]+=fixed[m]/r
  vals=np.linalg.solve(A,rhs);volt=lambda n:fixed[find(n)]if find(n)in fixed else float(vals[idx[find(n)]])
  dc=volt(ends['0'])-(volt(ends['1'])if len(expect)==2 else 0);late=result['metrics']['incrementalLateVoltageV'];relative=abs(late-dc)/max(abs(dc),1e-12)
  if dc<=0 or relative>.005:reasons.append('unloaded-SD-step-not-within-half-percent-ideal-DC-reference')
  dc={'idealDcReceiverV':dc,'actualSavedLateV':late,'relativeDifference':relative,'comparisonTolerance':.005,'scope':'Half-percent numerical sensitivity control matching producer settling proxy, not device operating tolerance. IdealwireDC valid here becauseSD_CLKhasnoDCshuntload.'}
 return {'acceptedNecessarySemantics':not reasons,'reasons':reasons,'unreachableNodeCount':len(nodes-seen),'sourceProbePaths':paths,'idealDcComparison':dc}
def load(id):
 d=S/'cases'/id;return(d/'netlist.txt').read_text().splitlines(),json.load(open(d/'case.json')),json.load(open(d/'result.json'))
sd,sp,sr=load('SD_CLK-to-card-typ');good=analyze(sd,sp,sr,True);assert good['acceptedNecessarySemantics']
z,zp,zr=load('SYSBOOT1-video-typ');zero=analyze(z,zp,zr);assert not zero['acceptedNecessarySemantics']and 'zero-or-nonfinite-excited-response'in zero['reasons']
# Break the source route while preserving the source, receiver and EVERY cap.
first=next(i for i,l in enumerate(sd)if l.startswith('Rn0_'));broken=sd[:];f=broken[first].split();f[2]='intentional_isolated_route';broken[first]=' '.join(f);bad=analyze(broken,sp,sr);assert not bad['acceptedNecessarySemantics'];assert [x for x in sd if x.startswith('C')]==[x for x in broken if x.startswith('C')]
u,up,ur=load('USB-HS-to-connector-typ');ugood=analyze(u,up,ur);assert ugood['acceptedNecessarySemantics'];wrong=[x.replace('p -0.8)','p 0.8)')if x.startswith('Vsrc1 ')else x for x in u];assert wrong!=u;same=analyze(wrong,up,ur);assert not same['acceptedNecessarySemantics']and'source-sign-or-amplitude-not-planned'in same['reasons']
# Nonzero receiver does not admit a silently disconnected passive spur.
spur=analyze(sd+['Cintentional_lost_load disconnected_spur 0 10p'],sp,sr);assert not spur['acceptedNecessarySemantics']and spur['unreachableNodeCount']==1
r={'scope':'Actual saved models plus tiny graph/DC mutation controls, no new time-domain/field solve or active writes.','positiveSD':good,'oldZeroRGBRejected':zero,'brokenSourceRouteGroundCapsUnchangedRejected':bad,'positiveUsbPlannedOppositeSource':ugood,'sameSignDifferentialSourceRejected':same,'nonzeroReceiverButMissingLoadSpurRejected':spur,'allControlsPassed':True,'sourceJsonFiniteExit0DoesNotOverrideSemanticGate':True,'sourceHashes':{str(S/'cases'/id/name):H((S/'cases'/id/name).read_bytes())for id in ['SD_CLK-to-card-typ','SYSBOOT1-video-typ','USB-HS-to-connector-typ']for name in ['netlist.txt','case.json','result.json']},'physicalPass':False}
(P/'semantic-negative-controls.json').write_text(json.dumps(r,indent=2)+'\n');print(H((P/'semantic-negative-controls.json').read_bytes()),good)
