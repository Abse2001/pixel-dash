#!/usr/bin/env python3
"""Transfer reviewed IC apertures by pin/geometry, preserving all input copper/source/placement."""
import argparse,copy,hashlib,json,math
from pathlib import Path
BASE='0e2e3d5d15d3e8c25cfd2793d4da7981e8f09926d5a10a7dbca9da69ecb7f06d'
REFERENCES={'lt3041-footprint-review/after.circuit.json':'1b77c0849274e86023e3038bf47686dfe8284e36bcfee7dc1745ec9571d1da29','aux-footprint-review/aux-manufacturing-fragment.json':'83888a663f35cbe4d3df7fe7e149d6092011cb044e59b32330ca684f13fdb876'}
def sha(b):return hashlib.sha256(b).hexdigest()
def maps(rows):
 src={q['source_component_id']:q for q in rows if q['type']=='source_component'}
 return {src[q['source_component_id']]['name']:q for q in rows if q['type']=='pcb_component'}
def local(c,x,y):
 t=math.radians(-c.get('rotation',0));dx=x-c['center']['x'];dy=y-c['center']['y'];x=dx*math.cos(t)-dy*math.sin(t);y=dx*math.sin(t)+dy*math.cos(t)
 return (-x if c['layer']=='bottom' else x),y
def world(c,x,y):
 if c['layer']=='bottom':x=-x
 t=math.radians(c.get('rotation',0));return c['center']['x']+x*math.cos(t)-y*math.sin(t),c['center']['y']+x*math.sin(t)+y*math.cos(t)
def key(c,p):
 x,y=local(c,p['x'],p['y']);return(tuple(p['port_hints']),round(x,7),round(y,7),p['shape'],p['width'],p['height'])
def ldo_audit(rows,golden):
 pcs=maps(rows);gc=maps(golden)['U_LT_TOP'];c=pcs['U_CARRIER_LDO'];assert c['layer']=='top' and c['rotation']==180
 pads=[q for q in rows if q['type']=='pcb_smtpad' and q['pcb_component_id']==c['pcb_component_id']];gp=[q for q in golden if q['type']=='pcb_smtpad' and q['pcb_component_id']==gc['pcb_component_id']];assert len(pads)==len(gp)==15
 ports={q['pcb_port_id']:q for q in rows if q['type']=='pcb_port'};sp={q['source_port_id']:q for q in rows if q['type']=='source_port'};gpp={q['pcb_port_id']:q for q in golden if q['type']=='pcb_port'};gsp={q['source_port_id']:q for q in golden if q['type']=='source_port'};checks=[]
 for q in pads:
  g=next(v for v in gp if v['port_hints']==q['port_hints']);s=sp[ports[q['pcb_port_id']]['source_port_id']];gs=gsp[gpp[g['pcb_port_id']]['source_port_id']]
  assert key(c,q)==key(gc,g),'LDO land mismatch';assert s['pin_number']==gs['pin_number'];assert s['name']==gs['name'] or (s['pin_number']==15 and s['name']=='EPAD_GND' and gs['name']=='EP_GND'),'Source function mismatch'
  assert abs(ports[q['pcb_port_id']]['x']-q['x'])<1e-9 and abs(ports[q['pcb_port_id']]['y']-q['y'])<1e-9
  checks.append({'pin':s['pin_number'],'sourceFunction':s['name'],'localLand':list(key(c,q)[1:]),'passed':True})
 return checks

def build(raw,root):
 assert sha(raw)==BASE,'Unreviewed power fragment';before=json.loads(raw);after=copy.deepcopy(before);pcs=maps(after);refs={}
 for f,h in REFERENCES.items():
  b=(root/f).read_bytes();assert sha(b)==h,'Reference changed';refs[f]=json.loads(b)
 checks=ldo_audit(before,refs['lt3041-footprint-review/after.circuit.json']);added=[];transferred=[]
 for target,reference,gname in [('U_CARRIER_LDO','lt3041-footprint-review/after.circuit.json','U_LT_TOP'),('U_AUX_EFUSE','aux-footprint-review/aux-manufacturing-fragment.json','U_AUX_EFUSE'),('U_CARRIER_LIMIT','aux-footprint-review/aux-manufacturing-fragment.json','U_CARRIER_LIMIT')]:
  rows=refs[reference];gc=maps(rows)[gname];c=pcs[target];gp=[q for q in rows if q['type']=='pcb_smtpad' and q['pcb_component_id']==gc['pcb_component_id']];tp=[q for q in after if q['type']=='pcb_smtpad' and q['pcb_component_id']==c['pcb_component_id']];assert len(gp)==len(tp);lookup={key(c,q):q for q in tp};padmap={}
  for g in gp:
   q=lookup[key(gc,g)];q['soldermask_margin']=g['soldermask_margin'];padmap[g['pcb_smtpad_id']]=q
  for v in rows:
   if v['type']!='pcb_solder_paste' or v['pcb_component_id']!=gc['pcb_component_id']:continue
   q=copy.deepcopy(v);q['pcb_component_id']=c['pcb_component_id'];q['pcb_smtpad_id']=padmap[v['pcb_smtpad_id']]['pcb_smtpad_id'];q['pcb_solder_paste_id']='paste_carrier_review_'+target+'_'+str(len(added));q['layer']=c['layer']
   if q['shape']=='polygon':
    q['points']=[dict(zip(('x','y'),world(c,*local(gc,vv['x'],vv['y'])))) for vv in v['points']]
   else:q['x'],q['y']=world(c,*local(gc,v['x'],v['y']))
   added.append(q)
  transferred.append({'component':target,'reference':reference,'matchedCopperLands':len(tp),'pasteApertures':sum(q['pcb_component_id']==c['pcb_component_id'] for q in added)})
 wire=pcs['J_AUX_WIRE']['pcb_component_id'];icids={pcs[n]['pcb_component_id'] for n in ['U_CARRIER_LDO','U_AUX_EFUSE','U_CARRIER_LIMIT']};passive=0
 for q in after:
  if q['type']!='pcb_smtpad' or q['pcb_component_id'] in icids or q['pcb_component_id']==wire:continue
  assert q['shape']=='rect';q['soldermask_margin']=.025
  added.append(dict(type='pcb_solder_paste',pcb_solder_paste_id='paste_carrier_review_passive_'+str(passive),pcb_component_id=q['pcb_component_id'],pcb_smtpad_id=q['pcb_smtpad_id'],shape='rect',layer=q['layer'],x=q['x'],y=q['y'],width=q['width'],height=q['height']));passive+=1
 assert len(before)==len(after) and not any(q['type']=='pcb_solder_paste' for q in before)
 for a,b in zip(before,after):
  clean=lambda q:{k:v for k,v in q.items() if k!='soldermask_margin'}
  assert clean(a)==clean(b),'Forbidden source/copper/placement change'
 after.extend(added)
 return after,{'inputSha256':sha(raw),'referencesSha256':REFERENCES,'ldo15LandAndSourceFunctionAudit':checks,'reviewedIcPatternsTransferred':transferred,'passiveOneToOneCandidatePastePads':passive,'customWirePasteOmitted':True,'inputCopperPadsPreserved':85,'allSourceAndPlacementRecordsPreserved':True,'addedPasteApertures':len(added),'stencilProcessHold':{'RPWmm':.1,'DBVandLT3041mm':.125,'passives':'1:1 candidate; paste volume/process qualification outstanding'},'fullNativeAdopted':False,'manufacturingApproval':False}
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',type=Path);p.add_argument('output',type=Path);p.add_argument('receipt',type=Path);a=p.parse_args();r,n=build(a.input.read_bytes(),Path(__file__).resolve().parent.parent);a.output.write_text(json.dumps(r,separators=(',',':')));n['outputSha256']=sha(a.output.read_bytes());n['producerSha256']=sha(Path(__file__).read_bytes());a.receipt.write_text(json.dumps(n,indent=2)+'\n')
