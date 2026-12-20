"""Independent all528 corrected netlist semantic/DC reference, no channel solve."""
from pathlib import Path
import json,gzip,collections,math,re,hashlib,ast,resource,signal
resource.setrlimit(resource.RLIMIT_AS,(3*2**30,3*2**30));signal.alarm(120)
import numpy as np
from scipy.sparse import lil_matrix
from scipy.sparse.linalg import spsolve
P=Path(__file__).parent;S=Path('/workspace/hdmi-wholeboard-si');sha=lambda b:hashlib.sha256(b).hexdigest()
# Reuse only our independently controlled graph/source checker, omitting response
# evaluation because the new field/step run may not yet be complete.
from importlib.util import spec_from_file_location,module_from_spec
spec=spec_from_file_location('semantic_gate_v2',P/'semantic-gate-v2.py');module=module_from_spec(spec);spec.loader.exec_module(module);analyze=module.analyze

def dc(lines):
 nodes={'0'};parent={};rs=[];ss={};probes={};il=[]
 for ln in lines:
  f=ln.split()
  if not f:continue
  k=f[0][0].upper();tag=f[0]
  if k not in 'RLCV'and tag!='XLINE':raise AssertionError(tag)
  a,b=f[1:3];nodes.update([a,b])
  if tag.startswith('Crx'):probes[tag[3:]]=a
  if k=='R':rs.append((a,b,float(f[3])))
  elif k=='L':il.append((a,b))
  elif k=='V':ss[a]=float(re.search(r'PWL\((.*)\)',ln).group(1).split()[-1])
  elif tag=='XLINE':
   # Exact DC copper resistance for this declared trace-thickness model; no AC field solve.
   length=float(f[5]);layer=f[6];width=float(f[7])*1e-3;t=.035e-3 if layer in ['top','bottom']else .0152e-3;rs.append((a,b,1.72e-8*length/(width*t)))
 parent={n:n for n in nodes}
 def root(n):
  while parent[n]!=n:parent[n]=parent[parent[n]];n=parent[n]
  return n
 for a,b in il:parent[root(a)]=root(b)
 fixed={root('0'):0.};fixed.update({root(n):v for n,v in ss.items()});unknown=sorted({root(n)for n in nodes}-fixed.keys());ix={n:i for i,n in enumerate(unknown)};A=lil_matrix((len(ix),len(ix)));rhs=np.zeros(len(ix))
 for a,b,r in rs:
  assert r>0;a,b=root(a),root(b)
  if a==b:continue
  for n,m in [(a,b),(b,a)]:
   if n in ix:
    A[ix[n],ix[n]]+=1/r
    if m in ix:A[ix[n],ix[m]]-=1/r
    else:rhs[ix[n]]+=fixed[m]/r
 z=spsolve(A.tocsr(),rhs);assert np.isfinite(z).all();v=lambda n:fixed[root(n)]if root(n)in fixed else float(z[ix[root(n)]]);rv=[v(probes[str(i)])for i in range(len(probes))];return rv[0]-rv[1]if len(rv)==2 else rv[0]
idx=json.load(open(S/'repair-circuit-diff.json'));assert idx['count']==528;rows=[]
for c in idx['rows']:
 path=S/'repair-models'/(c['id']+'.netlist.gz');raw=gzip.decompress(path.read_bytes());assert sha(raw)==c['newNetlistSha256'];planraw=Path(c['casePath']).read_bytes();assert sha(planraw)==c['caseSha256'];plan=json.loads(planraw);lines=raw.decode().splitlines();g=analyze(lines,plan,None);assert g['acceptedNecessarySemantics'],(c['id'],g);v=dc(lines);assert math.isfinite(v)and v>0;maxdrive=plan['io']['v']*len(plan['nets']);assert v<=maxdrive*(1+1e-6),(c['id'],v,maxdrive);rows.append({'id':c['id'],'newNetlistSha256':c['newNetlistSha256'],'caseSha256':c['caseSha256'],'sourceProbeAndAllModeledNodesReachable':True,'plannedSourcePolarityCorrect':True,'dcReferenceV':v,'openCircuitIncrementV':maxdrive,'dcReferenceGain':v/maxdrive,'actualNewWaveformAdmitted':False})
out={'scope':'Independent correctednetlist source/probe/allmodeled-node/polarity +linearDCreference ONLY; actualnewwaveformsnotyetadmitted. DCuses Ractual+Rdrv+Rrx,Lshort,Copen,XLINE declaredCuDCresistance; no nonlinear pins or GNDreturn impedance.','count':len(rows),'all528PreflightPassed':True,'allPositiveNonzeroPassiveDcGains':True,'cases':rows,'inputIndexSha256':sha((S/'repair-circuit-diff.json').read_bytes()),'independentGateSourceSha256':sha((P/'semantic-gate-v2.py').read_bytes()),'physicalPass':False};(P/'repaired-model-preflight.json').write_text(json.dumps(out,indent=2)+'\n');print(sha((P/'repaired-model-preflight.json').read_bytes()),len(rows),min(q['dcReferenceGain']for q in rows),max(q['dcReferenceGain']for q in rows))
