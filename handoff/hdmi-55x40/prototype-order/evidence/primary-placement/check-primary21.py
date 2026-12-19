#!/usr/bin/env python3
"""Consolidate prior primary15 + independently check diode/crystal14pins. No CPL writes."""
import collections,csv,gzip,hashlib,html,json,math,subprocess,sys
from pathlib import Path
P=Path(__file__).resolve().parent;R=Path('/workspace/hdmi-baseline');H=R/'handoff/hdmi-55x40';N=Path('/workspace/hdmi-ms-connector-paste-v1/candidate.circuit.json.gz')
SH=lambda b:hashlib.sha256(b).hexdigest()
raw=gzip.decompress(N.read_bytes());assert SH(raw)=='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6';r=json.loads(raw)
subprocess.run([sys.executable,str(P/'replay-active67.py')],check=True)
subprocess.run([sys.executable,str(P/'power-replay/review.py'),str(N),str(P/'replayed-power71.json')],check=True)
src={x['source_component_id']:x for x in r if x['type']=='source_component'};pc={src[x['source_component_id']]['name']:x for x in r if x['type']=='pcb_component'};sp={x['source_port_id']:x for x in r if x['type']=='source_port'};pp={x['pcb_port_id']:x for x in r if x['type']=='pcb_port'}
coh=collections.defaultdict(list);nets=collections.defaultdict(set)
for s in sp.values():coh[s.get('subcircuit_connectivity_map_key')].append([src[s['source_component_id']]['name'],s['pin_number'],s['name']])
for x in r:
 if x.get('net_name')and x.get('subcircuit_connectivity_map_key'):nets[x['subcircuit_connectivity_map_key']].add(x['net_name'])
def actual(ref):
 c=pc[ref];ans={}
 for x in r:
  if x['type']!='pcb_smtpad'or x['pcb_component_id']!=c['pcb_component_id']or not x.get('pcb_port_id'):continue
  q=pp[x['pcb_port_id']];s=sp[q['source_port_id']];n=s['pin_number'];assert n not in ans and abs(q['x']-x['x'])+abs(q['y']-x['y'])<1e-9
  ans[n]={'pin':n,'padId':x['pcb_smtpad_id'],'pcbPortId':q['pcb_port_id'],'sourcePortId':s['source_port_id'],'sourceName':s['name'],'sourceHints':s.get('port_hints',[]),'XYmm':[x['x'],x['y']],'ownSideViewXYmm':[(-x['x']if c['layer']=='bottom'else x['x']),x['y']],'netKey':s.get('subcircuit_connectivity_map_key'),'namedNets':sorted(nets[s.get('subcircuit_connectivity_map_key')])}
 return c,ans
def key(ref,n):return next(x for x in sp.values()if src[x['source_component_id']]['name']==ref and x['pin_number']==n).get('subcircuit_connectivity_map_key')
new=[];expected={'D_HDMI_SCL':'HDMI0_SCL','D_HDMI_SDA':'HDMI0_SDA','D_HDMI_HPD':'HDMI0_HOTPLUG','D_HDMI_CEC':'HDMI0_CEC'}
for ref in [*expected,'D_HDMI_CEC_BIAS','Y_OSC0']:
 c,ps=actual(ref);mpn=src[c['source_component_id']]['manufacturer_part_number'];angle=c['rotation']
 if ref.startswith('D_'):
  assert len(ps)==2 and 'C'in ps[1]['sourceHints']and 'A'in ps[2]['sourceHints']
  if ref in expected:
   assert mpn=='PESD5V0S1UL,315'and ps[1]['namedNets']==[expected[ref]]and ps[2]['namedNets']==['GND']
   doc='Nexperia PESD5V0S1UL 2025-12-01 p2 transparent TOP; 1K cathode/bar,2A anode'
   url='https://assets.nexperia.com/documents/data-sheet/PESD5V0S1UL.pdf';sha='8ddea76afa74f87de5d3662e4d9149bf7397761fa99dc29b44bfbe42872d447e';pages='2'
  else:
   assert mpn=='RB751S40T1G'and key(ref,1)==key('R_HDMI_CEC_PU',2)and ps[2]['namedNets']==['VDD_3V3']
   doc='onsemi RB751S40T1/D Rev9 p1 actual marking/STYLE1; p3 TOP mechanical,1cathode polarity band,2anode. Microdot can be either location.'
   url='https://www.onsemi.com/pdf/datasheet/rb751s40t1-d.pdf';sha='d37a410ed972f1d2859ad01f6d305f7236c1dc77abecd50344dbd8274fdaa682';pages='1/3'
  # The primary TOP has pin1 left. Native bottom is reflected before native rotation.
  ownangle=(-angle if c['layer']=='bottom'else angle)%360
  dx,dy=ps[1]['ownSideViewXYmm'][0]-(-c['center']['x']if c['layer']=='bottom'else c['center']['x']),ps[1]['XYmm'][1]-c['center']['y'];a=math.radians(-ownangle);xx=dx*math.cos(a)-dy*math.sin(a);yy=dx*math.sin(a)+dy*math.cos(a);assert xx<-.3 and abs(yy)<1e-6
  for n in [1,2]:ps[n]['primaryFunction']='K/cathode'if n==1 else'A/anode'
  instruction='Cathode marking bar/band must face pin1 coordinate; use band, not text/microdot. Do not add a raw-angle correction without vendor convention.'
 else:
  assert mpn=='TXM24M0004322DBCDO00T'and len(ps)==4 and c['layer']=='top'and angle==90
  assert ps[2]['namedNets']==ps[4]['namedNets']==['GND']and key(ref,1)==key('C_OSC0_OUT',2)and key(ref,3)==key('C_OSC0_IN',2)
  # Manufacturer lid outline: 1SW,2SE,3NE,4NW. Opposite underside drawing explicitly reverses rows.
  ideal={1:(-1,-1),2:(1,-1),3:(1,1),4:(-1,1)}
  for n,z in ps.items():
   dx,dy=z['XYmm'][0]-c['center']['x'],z['XYmm'][1]-c['center']['y'];a=math.radians(-angle);x,y=dx*math.cos(a)-dy*math.sin(a),dx*math.sin(a)+dy*math.cos(a);ix,iy=ideal[n];assert x*ix>1 and y*iy>.8;z['primaryFunction']='case/GND'if n in [2,4]else'resonator terminal'
  doc='Exact Yajingxin/雅晶鑫 TXM24M0004322DBCDO00T p1 lid/underside outline+connection;1/3resonator,2/4GND. No distinct lid pin1 mark specified.'
  url='https://datasheet.lcsc.com/datasheet/pdf/91642ed9226ccc2fc79e135d8be61f58.pdf?productCode=C362341';sha='13139cb4690e0ea6bb23fedcc0c3eadfd571fc342d2411c273bfd448887df26b';pages='1';ownangle=90
  instruction='Match long axis/current numbered pads:1/3resonator,2/4case ground; a90deg mistake swaps these groups. No invented visible pin1 dot;180deg exchanges electrically symmetric pairs only.'
 new.append({'ref':ref,'mpn':mpn,'side':c['layer'],'centerMm':c['center'],'rawNativeAngle':angle,'manufacturerTopEquivalentOwnSideCcwDeg':ownangle,'primaryDocument':doc,'primaryUrl':url,'primarySha256':sha,'primaryPages':pages,'primaryDiagramVisuallyInspected':True,'pins':[ps[n]for n in sorted(ps)],'previewAcceptance':instruction,'factoryZeroKnown':False})
(P/'new-diode-crystal14.json').write_text(json.dumps({'nativeSha256':SH(raw),'parts':new,'physicalPins':14,'noSourcePadFunctionOrOrientationMismatchFound':True,'actualFactoryPlacementPreviewReviewed':False},indent=2)+'\n')
old67=json.loads((P/'actual67-pin-review.json').read_text());old71=json.loads((P/'replayed-power71.json').read_text());rows=[]
for q in old67['parts']:
 c=pc[q['reference']];a=q['primaryTopReferenceToFootprintZeroOffsetDeg'];ps=q['pins'];fn=ps[0]['primaryFunction'];x,y=ps[0]['XYmm'];rows.append({'ref':q['reference'],'mpn':q['source']['manufacturer_part_number'],'side':c['layer'],'raw_native_angle':c['rotation'],'manufacturer_reference_angle_ccw_own_side':(c['rotation']+a)%360,'reference_offset_from_native_footprint_zero':a,'pin1_x_top_mm':x,'pin1_y_top_mm':y,'pin1_function':fn,'primary_evidence':'Replayed same-native original-ms-active67-pin-review; primary-sha256.json','preview_target':'Physical package pin1/index at given coordinate; all numbered pad ordering matches primary TOP under stated reference','factory_zero_known':False})
for q in old71['parts']:
 c=pc[q['ref']];ps=q['pins'];x,y=q['pin1WorldXYmm'];rows.append({'ref':q['ref'],'mpn':q['mpn'],'side':c['layer'],'raw_native_angle':c['rotation'],'manufacturer_reference_angle_ccw_own_side':q['manufacturerTopReferenceDegrees'],'reference_offset_from_native_footprint_zero':(q['manufacturerTopReferenceDegrees']-c['rotation'])%360,'pin1_x_top_mm':x,'pin1_y_top_mm':y,'pin1_function':ps[0]['manufacturerFunction'],'primary_evidence':'Replayed same-native original-ms-power-pin-review; power-replay/primary-contract.json','preview_target':'Physical package pin1/index at given coordinate; reference drawing explicitly identified in primary contract','factory_zero_known':False})
for q in new:
 x,y=q['pins'][0]['XYmm'];rows.append({'ref':q['ref'],'mpn':q['mpn'],'side':q['side'],'raw_native_angle':q['rawNativeAngle'],'manufacturer_reference_angle_ccw_own_side':q['manufacturerTopEquivalentOwnSideCcwDeg'],'reference_offset_from_native_footprint_zero':'BOTTOM viewing transform, not library offset'if q['side']=='bottom'else 0,'pin1_x_top_mm':x,'pin1_y_top_mm':y,'pin1_function':q['pins'][0]['primaryFunction'],'primary_evidence':q['primaryDocument']+'; '+q['primaryUrl'],'preview_target':q['previewAcceptance'],'factory_zero_known':False})
assert len(rows)==21 and len({q['ref']for q in rows})==21
cpl=H/'ms7210-minimal-clearance/exact-sourcing/assembly-overlay-replay/cpl-native-orientation-review.csv';assert SH(cpl.read_bytes())=='6f20a97a698c5ccc577a609bcc5a9abea5a78dab82c88fe44446443bea87ab61';cr={x['Designator']:x for x in csv.DictReader(cpl.open())}
for q in rows:assert cr[q['ref']]['Layer']==q['side']and float(cr[q['ref']]['Rotation'])==q['raw_native_angle']
with(P/'primary21-preview-targets.csv').open('w',newline='')as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(sorted(rows,key=lambda x:x['ref']))
# Add the seven prior witnesses without confusing numbered carrier inference with a physical header mark.
allrows=[dict(q,review_status='Primary numbered/function orientation reviewed; actual machine preview pending')for q in rows]
prev=json.loads((H/'ms-final-assembly-review/placement-review.json').read_text());assert prev['nativeSha256']==SH(raw)
for q in prev['components']:
 ref=q['reference'];c,ps=actual(ref);pin=q['pins'][0];assert pin['boardTopXyMm']==ps[1]['XYmm']and pin['padId']==ps[1]['padId']
 x,y=ps[1]['XYmm'];a=q['manufacturerTopDrawingEquivalentRotationCcwDeg'];isheader=ref in ['J1','J2']
 allrows.append({'ref':ref,'mpn':q['exactMpn'],'side':q['side'],'raw_native_angle':q['rawNativeCplRotationDeg'],'manufacturer_reference_angle_ccw_own_side':''if isheader else a,'reference_offset_from_native_footprint_zero':''if isheader else q['manufacturerTopDrawingReferenceOffsetFromNativeDeg'],'pin1_x_top_mm':x,'pin1_y_top_mm':y,'pin1_function':'Header local1; J2 corresponds intended officialCM4 global101'if isheader else(q['pins'][0].get('primaryFunction')or'Primary ordinal1'),'primary_evidence':q['primaryReference']['url'],'preview_target':'Match numbered carrier witness and physical connector contact/index; primary Hirose physical index/library-zero remains unverified'if isheader else'Physical primary pin1/function arrangement at given current pad coordinate; no blanket library angle correction','factory_zero_known':False,'review_status':'Intended official carrier numbered array correlated; physical plug mark/library zero pending'if isheader else'Existing same-native primary pin atlas reused; actual machine preview pending'})
for ref,mpn,a in [('U1','AM3354BZCZD80',0),('U_DDR','MT41K512M16VRP-107 IT:P',270)]:
 c,ps=actual(ref);x,y=ps[1]['XYmm'];allrows.append({'ref':ref,'mpn':mpn,'side':'top','raw_native_angle':c['rotation'],'manufacturer_reference_angle_ccw_own_side':a,'reference_offset_from_native_footprint_zero':0,'pin1_x_top_mm':x,'pin1_y_top_mm':y,'pin1_function':'A1','primary_evidence':'original-ms-bga-orientation-review/primary-provenance.json and420-ball TOP review','preview_target':'Match A1 NW forU1/NE forU_DDR in globalTOP against exact-package primary atlas; no library zero inferred','factory_zero_known':False,'review_status':'Existing same-native primary420-ball TOP/A1 review reused; actual machine preview pending'})
assert len(allrows)==28 and len({q['ref']for q in allrows})==28
with(P/'all28-critical-primary-preview-targets.csv').open('w',newline='')as f:
 w=csv.DictWriter(f,fieldnames=list(allrows[0]));w.writeheader();w.writerows(sorted(allrows,key=lambda x:x['ref']))
# Simple original vector drawing, not a republished primary image.
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="1150" viewBox="0 0 1200 1150"><rect width="1200" height="1150" fill="white"/><style>text{font-family:monospace;font-size:15px}</style><text x="25" y="28">Current4f diode cathode / crystal pad targets: own-side viewing; no factory angles</text>']
for i,q in enumerate(new):
 cx=300+(i%2)*600;cy=195+(i//2)*360;under=q['side']=='bottom';svg.append(f'<text x="{cx-275}" y="{cy-130}">{html.escape(q["ref"])} {q["side"]}</text><text x="{cx-275}" y="{cy-107}">{html.escape(q["mpn"])}</text>');scale=80
 for pin in q['pins']:
  x,y=pin['XYmm'];x=(-x if under else x)-(-q['centerMm']['x']if under else q['centerMm']['x']);y=y-q['centerMm']['y'];xx,yy=cx+x*scale,cy-y*scale;svg.append(f'<rect x="{xx-16}" y="{yy-13}" width="32" height="26" fill="{chr(35)+"b91c1c"if pin["pin"]==1 else chr(35)+"b87b24"}"/><text x="{xx}" y="{yy+5}" text-anchor="middle" fill="white">{pin["pin"]}</text>')
  if pin['pin']==1:svg.append(f'<text x="{cx-275}" y="{cy+140}">TOP target1 ({pin["XYmm"][0]:.6f},{pin["XYmm"][1]:.6f})mm</text>')
 svg.append(f'<text x="{cx-275}" y="{cy+170}">{"BAR/BAND must face red cathode pad1"if q["ref"].startswith("D_")else"No distinct lid index mark claimed;1/3signal,2/4GND"}</text>')
svg.append('</svg>');(P/'diode-crystal-preview-witness.svg').write_text(''.join(svg))
summary={'nativeSha256':SH(raw),'actualCplSha256':SH(cpl.read_bytes()),'previousPrimary15ReplayedPins':138,'newPrimary6BoundPins':14,'total21PartsPins':152,'orientationMismatchFoundInScope':False,'actualVendorPlacementPreviewSeen':False,'numericVendorAngleCorrectionEstablished':False,'nativeBomCplChanged':False,'factoryZeroKnown':False,'scope':'Primary source/pad ordinal orientation and functional polarity; excludes physical incoming mark/feeder identity and vendor library convention.'}
summary.update(criticalTableRefs=28,existingPriorSevenWitnessesReused=True,headerPhysicalMarkNotEstablished=['J1','J2'],crystalDistinctLidPin1MarkSpecified=False)
(P/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))
