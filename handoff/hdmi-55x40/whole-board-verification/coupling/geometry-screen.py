from pathlib import Path
import json,math,collections,hashlib,re,time,resource,signal
resource.setrlimit(resource.RLIMIT_AS,(3*2**30,3*2**30));signal.alarm(180)
import numpy as np
P=Path(__file__).parent;S=Path('/workspace/hdmi-wholeboard-si');raw=(S/'inputs4f/copper.json').read_bytes();cu=json.loads(raw);pop=json.load(open('/workspace/hdmi-wholeboard-inventory/population.json'));inv=json.load(open(S/'net-endpoints.json'))['nets'];pow=json.load(open('/workspace/hdmi-wholeboard-power/power-report.json'));excluded={q['net']for q in pow['powerNetInventory']if q['classification']!='signal-or-other'}|{'GND','HDMI_CEC_BIAS','DDR_VREF','DDR_VTP','DDR_ZQ','HDMI_EXTRST'}
# Explicit digital eligibility; unrecognized nets are excluded, not assumed GPIO.
def cl(n):
 if n in excluded or n not in inv or not inv[n]:return None
 if re.match(r'^DDR_(?:D\d|DQ|DQM|A\d|BA\d|CK|CS|CKE|ODT|RESET|CAS|RAS|WE)',n):return'DDR1v35'
 if re.match(r'^(?:TX[012][PN]|CLK[PN])$',n):return'TMDS'
 if n in ['USB0_DP','USB0_DM']:return'USB'
 if re.match(r'^(?:SYSBOOT|LCD_|GPIO\d|SD_|HDMI_|HDMI0_|ID_|SDA|SCL|UART|PI_LED|RUN_PG|CPU_|GLOBAL_EN|CAM_|DISP_|EMMC_)',n):return'GPIO3v3'
 return None
parent={n:n for n in inv}
def find(n):
 while parent[n]!=n:parent[n]=parent[parent[n]];n=parent[n]
 return n
byref=collections.defaultdict(set)
for n,ps in inv.items():
 for p in ps:byref[p['ref']].add(n)
# Physical resistor-split signal aliases (all values): no rail or analog bias crossed.
for p in pop['components']:
 if p['fitted']and p['native'].get('resistance')is not None:
  es=list(byref[p['ref']])
  if len(es)==2 and all(cl(n)for n in es):parent[find(es[0])]=find(es[1])
# Differential mates must never be treated as independent aggressors.
for a,b in [('USB0_DP','USB0_DM'),('DDR_CK','DDR_CKn')]+[(f'DDR_DQS{i}',f'DDR_DQSn{i}')for i in [0,1]]+[(f'TX{i}P',f'TX{i}N')for i in range(3)]+[('CLKP','CLKN')]:
 if a in parent and b in parent:parent[find(a)]=find(b)
allsegs=[];segs=collections.defaultdict(list);excludedNames=set()
for t in cu['traces']:
 n=t['net']
 for a,b in zip(t['pts'],t['pts'][1:]):
  allsegs.append(1)
  if cl(n)is None:excludedNames.add(n);continue
  if math.hypot(b['x']-a['x'],b['y']-a['y'])>1e-6:segs[t['layer']].append((n,t['w'],a['x'],a['y'],b['x'],b['y']))
assert len(allsegs)==21181
# Same projection/angle/overlap policy as referenceXtalk; analyze each segment pair once.
start=time.monotonic();groups=collections.defaultdict(lambda:{'overlapMm':0.,'segmentPairs':0,'minGapMm':1e9,'maxGapMm':0.,'maxWidthQuantizationErrorMm':0.});reject=collections.Counter();rawPairs=0
for layer,v in segs.items():
 A=np.array([x[2:]for x in v]);width=np.array([x[1]for x in v]);av=A[:,2:]-A[:,:2];al=np.linalg.norm(av,axis=1)
 for i,ss in enumerate(v):
  n,w,x0,y0,x1,y1=ss;u=av[i]/al[i];normal=np.array([-u[1],u[0]]);B=A[i+1:]
  if not len(B):continue
  d0=(B[:,:2]-[x0,y0])@normal;d1=(B[:,2:]-[x0,y0])@normal;q0=(B[:,:2]-[x0,y0])@u;q1=(B[:,2:]-[x0,y0])@u;ov=np.minimum(np.maximum(q0,q1),al[i])-np.maximum(np.minimum(q0,q1),0);parallel=np.abs(av[i+1:]@u)/(al[i+1:]+1e-12)>.956
  cand=np.flatnonzero(parallel&(np.minimum(abs(d0),abs(d1))<.6)&(ov>.05)&(np.sign(d0)==np.sign(d1)))
  for k in cand:
   j=i+1+k;m,aw,*_=v[j]
   if find(n)==find(m):reject['selfResistorAliasOrDiffMate']+=1;continue
   g=(abs(d0[k])+abs(d1[k]))/2-(w+aw)/2
   if g<.04:reject['projectedGapBelow40umUnsupported']+=1;continue
   if g>.5:continue
   avgw=(w+aw)/2
   if avgw<.075 or avgw>.3:reject['widthOutsideApproximationRange']+=1;continue
   qw=min([.1,.15,.25],key=lambda x:abs(avgw-x));qg=min([.05,.15,.3,.5],key=lambda x:abs(g-x));a,b=sorted([n,m]);row=groups[(a,b,layer,qw,qg)];row['overlapMm']+=float(ov[k]);row['segmentPairs']+=1;row['minGapMm']=min(row['minGapMm'],float(g));row['maxGapMm']=max(row['maxGapMm'],float(g));row['maxWidthQuantizationErrorMm']=max(row['maxWidthQuantizationErrorMm'],abs(w-qw),abs(aw-qw));rawPairs+=1
rows=[dict(victimAndAggressorNets=[a,b],layer=l,widthApproxMm=w,gapApproxMm=g,**r)for(a,b,l,w,g),r in sorted(groups.items())]
out={'nativeSha256':pop['nativeSha256'],'copperSha256':hashlib.sha256(raw).hexdigest(),'nativeSegments':21181,'eligibleDigitalSegments':sum(map(len,segs.values())),'eligibleDigitalNetClasses':{n:cl(n)for n in inv if cl(n)},'excludedNetNames':sorted(excludedNames),'sameLayerSegmentPairCandidates':rawPairs,'groupedCoupledIntervals':len(rows),'aliasesOrDiffMatesExcluded':{n:find(n)for n in parent if cl(n)},'unsupportedOrExcludedCounts':dict(reject),'sameLayerGroups':rows,'wallSeconds':time.monotonic()-start,'limitations':['Actualreferenceplanes/coplangroundshielding, broadsidecoupling, vias/pads/launches, returncuts not solved.','Equal-widthpairapproximation, coarsewidth/gapbins,17degreeprojection andoverlap sums mayovercount bends/redundantsegments; notphysicalworstbound.','Sourceedges/linevoltages are declaredsensitivityfixtures; no nonlinearIBIS/training/activitycorrelation.']};(P/'geometry.json').write_text(json.dumps(out,indent=2)+'\n');print({k:out[k]for k in ['nativeSegments','eligibleDigitalSegments','sameLayerSegmentPairCandidates','groupedCoupledIntervals','wallSeconds']})
