#!/usr/bin/env python3
"""Source-identical isolated95 west-cap placement increment; underside height remains unqualified."""
import copy,gzip,importlib.util,json,os
from pathlib import Path
from via_diagnostic_geometry import SHA,model,protection,record_hash,padded
here=Path(__file__).parent;src=Path('/workspace/hdmi-adv-primary95-integrated-v62');out=Path('/workspace/hdmi-adv-primary95-west-caps-v64');assert not out.exists();assert os.statvfs('/workspace').f_bavail*os.statvfs('/workspace').f_frsize>2147483648;raw=gzip.decompress((src/'native-floorplan.circuit.json.gz').read_bytes());assert SHA(raw)=='e5fd693bcc4eb25474ea7d4dbd9e39af6e8c3f913732e18fb2d83b7d62ab25ce';r=json.loads(raw);before=copy.deepcopy(r);sc={q['source_component_id']:q for q in r if q['type']=='source_component'};changes=[]
for ref in ['C_ADV_STAR_B2','C_ADV_STAR_B3','C_ADV_STAR_B4']:
 c=next(q for q in r if q['type']=='pcb_component' and sc[q['source_component_id']]['name']==ref);cid=c['pcb_component_id'];assert c['layer']=='top' and c['rotation']==0;assert sc[c['source_component_id']]['manufacturer_part_number']=='CL10K106MP8NRWC';cx,cy=c['center']['x'],c['center']['y'];owned=[]
 def trans(v,key=None):
  if key=='rotation':return copy.deepcopy(v)
  if isinstance(v,list):return [trans(x)for x in v]
  if not isinstance(v,dict):return copy.deepcopy(v)
  z={k:trans(x,k)for k,x in v.items()}
  if 'x'in v and'y'in v:z['x']=v['x']-.75 if ref.endswith('B2') else v['x'];z['y']=2*cy-v['y']-.1 if ref.endswith('B4') else v['y']+.1
  return z
 for i,q in enumerate(r):
  if q.get('pcb_component_id')!=cid:continue
  z=trans(q)
  if ref.endswith('B4'):
   if'layer'in z:z['layer']='bottom'
   if'layers'in z:z['layers']=['bottom']
   if q['type']=='pcb_component':z['rotation']=180
   if q['type']=='cad_component':z['rotation']=dict(x=180,y=0,z=180);z['position']['z']=-abs(q['position']['z'])
  owned.append(dict(type=q['type'],id=q.get(q['type']+'_id'),oldSha256=record_hash(q),newSha256=record_hash(z)));r[i]=z
 changes.append(dict(reference=ref,oldCenterMm=[cx,cy],newCenterMm=[cx,cy-.1] if ref.endswith('B4') else [cx-.75 if ref.endswith('B2') else cx,cy+.1],newSide='bottom'if ref.endswith('B4')else'top',relativeSideflipRotation180PreservesTerminalIdentityBeforeExplicitTranslation=ref.endswith('B4'),ownedRows=owned))
obs,holes=model(r);newids={q['id']for c in changes for q in c['ownedRows']if q['type']=='pcb_smtpad'};ddr=[o for o in obs if o['net'].startswith(('DDR_','VREF'))or o['net']=='VDDS_DDR'];ddr=[o for o in ddr if o['kind']!='pour'];fail=[];ddrMin=1e9
for a in obs:
 if a['id']not in newids:continue
 for b in obs:
  if a['layer']==b['layer']and a['net']!=b['net']:
   gap=a['core'].distance(b['core'])-a['radius']-b['radius'];req=.15 if b['kind']=='pad' else .1
   if gap<req-1e-8:fail.append(dict(pad=a['id'],other=b['id'],kind=b['kind'],net=b['net'],layer=a['layer'],gapMm=gap,requiredMm=req))
 for h in holes:
  gap=a['core'].distance(h['center'])-a['radius']-h['radius']
  if gap<.2-1e-8:fail.append(dict(pad=a['id'],other=h['id'],kind='bore',gapMm=gap,requiredMm=.2))
 for b in ddr:ddrMin=min(ddrMin,a['core'].distance(b['core'])-a['radius']-b['radius'])
assert [q for q in before if q['type'].startswith('source_')]==[q for q in r if q['type'].startswith('source_')];assert [q for q in before if q['type']in['pcb_trace','pcb_via','pcb_copper_pour','pcb_hole']]==[q for q in r if q['type']in['pcb_trace','pcb_via','pcb_copper_pour','pcb_hole']];out.mkdir();b=json.dumps(r,separators=(',',':')).encode();(out/'native-floorplan.circuit.json.gz').write_bytes(gzip.compress(b,mtime=0));sp=importlib.util.spec_from_file_location('delta',here.parent/'compact-circuit-delta.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);orig=Path('/workspace/hdmi-exact/restored/layout-zero-clearance.circuit.json').read_bytes();d=m.create(orig,b);assert m.restore(orig,d)==b;(out/'candidate.delta.json.gz').write_bytes(gzip.compress(m.encode(d),mtime=0));report=dict(inputSha256=SHA(raw),candidateSha256=SHA(b),producerSha256=SHA(Path(__file__).read_bytes()),changes=changes,sourceAllRowsAndExistingCopperUnchanged=True,newPadClearanceFindings=fail,projectedAllLayerDdrPadTraceViaMinimumMm=ddrMin,projectedDdrHalfMmGuardPassed=ddrMin>=.5,undersideComponentMaxHeightMm=1.0,matedHeightQualification=False,fullBodyAndGlobalChecksRequired=True,manufacturingHold=True);(out/'west-cap-repair-receipt.json').write_text(json.dumps(report,indent=2)+'\n');print(SHA(b),'localfindings',len(fail),'ddr',ddrMin);print(json.dumps(fail[:15],indent=2))
