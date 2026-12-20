"""Independent netlist conductor graph + nonzero response admission; no solver."""
from pathlib import Path
import json,hashlib,collections,math
P=Path(__file__).parent;S=Path('/workspace/hdmi-wholeboard-si');idx=json.load(open(S/'finalcase-index.json'))['cases'];out=[]
for c in idx:
 d=S/'cases'/c['id'];r=json.load(open(d/'result.json'));ls=(d/'netlist.txt').read_text().splitlines();adj=collections.defaultdict(set);src={};dst={}
 for ln in ls:
  f=ln.split()
  if not f:continue
  if f[0].startswith('Rdrv'):src[f[0][4:]]=f[2]
  if f[0].startswith('Crx'):dst[f[0][3:]]=f[1]
  if f[0][0].upper()in 'RL'or f[0]=='XLINE':
   a,b=f[1:3]
   if a!='0'and b!='0':adj[a].add(b);adj[b].add(a)
 checks=[]
 for leg,a in src.items():
  b=dst[leg];seen={a};q=[a]
  while q:
   for n in adj[q.pop()]:
    if n not in seen:seen.add(n);q.append(n)
  checks.append({'leg':leg,'sourceNode':a,'probeNode':b,'conductorPathWithoutGround':b in seen,'sourceConductorComponentNodes':len(seen),'probeHasConductorNeighbor':bool(adj[b])})
 m=r['metrics'];nonzero=max(abs(m['minimumStepV']),abs(m['maximumStepV']))>0
 out.append({'id':c['id'],'allLegsHaveConductorPath':all(x['conductorPathWithoutGround']for x in checks),'responseNonzero':nonzero,'finalV':m['incrementalLateVoltageV'],'peakAbsV':max(abs(m['minimumStepV']),abs(m['maximumStepV'])),'paths':checks})
r={'scope':'Model semantic admission. A positive finite source-to-receiver signal is required for these direct galvanic signal cases; no PCB open or physical failure is inferred from an extracted-model graph gap.','caseCount':len(out),'zeroResponseCaseCount':sum(not x['responseNonzero']for x in out),'disconnectedModelCaseCount':sum(not x['allLegsHaveConductorPath']for x in out),'casesWithNonzeroResponseAndGalvanicModelPath':sum(x['responseNonzero']and x['allLegsHaveConductorPath']for x in out),'priorIntegrityAdmissionIsNotElectricalValidity':True,'notAllNonzeroCasesAreElectricallyQualified':True,'expectedGainRequirement':'These direct galvanic signal paths must have positive nonzero DC/step transfer; exactzero is invalid. Presence+nonzero is necessary, not a plausible-amplitude or protocol guarantee. NumericalDCgain should also agree with source/termination/pullup resistor network before eye-use.','cases':out}
(P/'source-probe-semantic-admission.json').write_text(json.dumps(r,indent=2)+'\n');print({k:v for k,v in r.items()if k!='cases'})
