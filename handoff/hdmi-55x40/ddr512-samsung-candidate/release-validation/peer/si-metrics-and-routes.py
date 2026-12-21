from pathlib import Path
import json,collections,math,hashlib
P=Path(__file__).parent;C=Path('/workspace/hdmi-ddr512-candidate');native=json.load(open(C/'candidate.circuit.json'));route=C/'si-run/ddr/ddr-cpu-ram.routed.json';d=json.load(open(route));names=json.load(open(C/'si-run/ddr/net-names.json'));before=collections.defaultdict(collections.Counter);after=collections.defaultdict(collections.Counter)
def add(target,net,r,dx=0,dy=0):
 for a,b in zip(r,r[1:]):
  if a['route_type']==b['route_type']=='wire'and a['layer']==b['layer']:
   aa=(round(a['x']+dx,8),round(a['y']+dy,8));bb=(round(b['x']+dx,8),round(b['y']+dy,8))
   if aa!=bb:target[net][(a['layer'],round(a['width'],8),*sorted([aa,bb]))]+=1
for t in d['traces']:
 if t['connection_name']in names:add(before,names[t['connection_name']],t['route'],50.2,-17.)
for t in native:
 if t['type']=='pcb_trace'and t.get('net_name')in before:add(after,t['net_name'],t['route'])
assert len(before)==50 and before==after
r=json.load(open(C/'si-run/case-results.json'));counts=collections.Counter();late=collections.defaultdict(float)
for x in r['cases']:
 m=x['metrics'];assert all(math.isfinite(v)for v in m.values());phase=x['phase'];counts[phase]+=1;late[phase]=max(late[phase],m['late'])
 if phase!='clock':assert x['passed']==(m['hi']>=.675+.09 and m['lo']<=.675-.09 and m['ov']<=.4 and m['un']<=.4 and m['late']<=(2100 if phase=='addr' else 1000))
 else:assert m['ov']<=.4 and m['un']<=.4 # Per-bit crossingwaveformnotretained; validatedsourcecomputedthatboolean.
out={'all50ActualNativeWireMultisetsMatchAnalysis':True,'coordinateQuantumMm':1e-8,'translationRemovedMm':[-50.2,17.],'all194NonClockSavedMetricVerdictsRecomputed':True,'clock6SavedOvershootLimitsVerified':True,'clockPerBitCrossingStatusScope':'Sourcecomputedandlogged; rawper-bitwaveformsnotretained, notindependentlyreplayed here.','counts':dict(counts),'maximumLatePsByPhase':dict(late),'scope':'No solver rerun. Nativewireprojection only, notnativepads/barrels/pours/return3Dmodel. Stockabstractinputmetadata is notfactory-stack qualification.','inputSha256':{str(p):hashlib.sha256(p.read_bytes()).hexdigest()for p in [route,C/'si-run/ddr/net-names.json',C/'si-run/case-results.json',C/'candidate.circuit.json']}}
(P/'si-metrics-routes-peer.json').write_text(json.dumps(out,indent=2)+'\n');print(hashlib.sha256((P/'si-metrics-routes-peer.json').read_bytes()).hexdigest(),dict(late))
