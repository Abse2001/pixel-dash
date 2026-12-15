"""Source-bound placement/reference audit; does not convert to factory CPL angles."""
import argparse,csv,gzip,hashlib,json,math
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
C=lambda q:H(json.dumps(q,sort_keys=True,separators=(',',':')).encode())
p=argparse.ArgumentParser();p.add_argument('--native',type=Path,required=True);p.add_argument('--plan',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();raw=a.native.read_bytes();raw=gzip.decompress(raw)if raw[:2]==b'\x1f\x8b'else raw
assert H(raw)=='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6'
pr=a.plan.read_bytes();assert H(pr)=='5f58d504e6ff0f0edff773d1f81487d8a3fec10a0c3733053cbba008a2cd4973';plan={r['name']:r for r in json.loads(pr)['parts']}
r=json.loads(raw);src={x['source_component_id']:x for x in r if x['type']=='source_component'};sp={x['source_port_id']:x for x in r if x['type']=='source_port'};ports=[x for x in r if x['type']=='pcb_port'];pads={x.get('pcb_port_id'):x for x in r if x['type']=='pcb_smtpad'and x.get('pcb_port_id')};pc={src[x['source_component_id']]['name']:x for x in r if x['type']=='pcb_component'}
expect={'Q_CARRIER_DISCHARGE':('DMN2053UW-7',3,90),'U_EXTRST':('TPS3808G01DBVR',6,270),'U_HDMI':('MS7210',65,270),'J1':('DF40C-100DP-0.4V(51)',100,None),'J2':('DF40C-100DP-0.4V(51)',100,None)}
references={
'Q_CARRIER_DISCHARGE':{'url':'https://www.diodes.com/assets/Datasheets/DMN2053UW.pdf','pdfSha256':'7fabd1b866a75a68c0d6bdd48c7c5bb47aaa7f048085a3ce483b8d8697f5981d','pages':[1,6],'drawing':'DS41138 Rev2-2 SOT323 functional TOP view/suggested pad pattern'},
'U_EXTRST':{'url':'https://www.ti.com/lit/ds/symlink/tps3808.pdf','pdfSha256':'b25476cfb25be6ec75733b5a468123cc01a57996e4d75981cef11523876b0c83','pages':[19,36],'drawing':'DBV0006A4214840/G08/2024 TOP outline; exact order addendum'},
'U_HDMI':{'url':'https://datasheet.lcsc.com/datasheet/pdf/e4439f1d9c6dbcdd582eb2467d0e45cf.pdf?productCode=C2914249','pdfSha256':'be817ef43ceafac1178a734c21081295fef005a783e99a6f52ef666c146931d2','pages':[8,16],'drawing':'MS7210 B/0 pin map and QFN64 TOP/BOTTOM outline; PDF metadata MS1820'},
'J1':{'url':'https://www.hirose.com/en/product/p/CL0684-4032-1-51','pdfSha256':'25ef53c679a47f157c0e8eeb4d1b59348152e5494b559794084c9798e4546ee0','pages':[1,2,3],'drawing':'EDC3-311351-00 rev10 component/pattern, tape, mating views'},
'J2':{'url':'https://www.hirose.com/en/product/p/CL0684-4032-1-51','pdfSha256':'25ef53c679a47f157c0e8eeb4d1b59348152e5494b559794084c9798e4546ee0','pages':[1,2,3],'drawing':'EDC3-311351-00 rev10 component/pattern, tape, mating views'}}
roles={'Q_CARRIER_DISCHARGE':{1:'GATE (native pin convention)',2:'SOURCE (native pin convention)',3:'DRAIN (native pin convention)'},'U_EXTRST':{1:'RESET open-drain',2:'GND',3:'MR active-low',4:'CT',5:'SENSE',6:'VDD'},'U_HDMI':{1:'DVDD',20:'REXT',51:'PCLK',52:'D8 unused data input',65:'EPAD true die ground'}}
def rotate(x,y,angle):
 t=math.radians(angle);return(x*math.cos(t)-y*math.sin(t),x*math.sin(t)+y*math.cos(t))
def side_order(ref,pins,angle):
 v={k:rotate(q['boardTopDeltaMm'][0],q['boardTopDeltaMm'][1],-angle)for k,q in pins.items()}
 if ref=='U_HDMI':
  groups=[(range(1,17),0,-1,1,-1),(range(17,33),1,-1,0,1),(range(33,49),0,1,1,1),(range(49,65),1,1,0,-1)]
  for ids,axis,sgn,along,direction in groups:
   ids=list(ids);assert all(v[k][axis]*sgn>4 for k in ids);assert max(v[k][axis]for k in ids)-min(v[k][axis]for k in ids)<.0002;assert all((v[b][along]-v[a][along])*direction>.49 for a,b in zip(ids,ids[1:]))
 elif ref=='U_EXTRST':
  assert all(v[k][0]<-1 for k in [1,2,3])and all(v[k][0]>1 for k in [4,5,6]);assert v[1][1]>v[2][1]>v[3][1] and v[4][1]<v[5][1]<v[6][1]
 elif ref=='Q_CARRIER_DISCHARGE':assert v[1][0]<0 and v[2][0]>0 and v[1][1]<0 and v[2][1]<0 and v[3][1]>0
 return True
out=[];neg=[]
for ref,(mpn,count,angle)in expect.items():
 c=pc[ref];s=src[c['source_component_id']];assert s['manufacturer_part_number']==mpn;rows={}
 for pp in ports:
  if pp['pcb_component_id']!=c['pcb_component_id']:continue
  q=sp[pp['source_port_id']];pin=q.get('pin_number');assert isinstance(pin,int)and pin not in rows;pad=pads[pp['pcb_port_id']];dx,dy=pp['x']-c['center']['x'],pp['y']-c['center']['y'];under=(-dx,dy)if c['layer']=='bottom'else(dx,dy)
  rows[pin]={'pin':pin,'nativeSourcePortId':q['source_port_id'],'nativeSourcePortName':q.get('name'),'sourceConnectivityKey':q.get('subcircuit_connectivity_map_key'),'pcbPortId':pp['pcb_port_id'],'padId':pad['pcb_smtpad_id'],'boardTopXyMm':[pp['x'],pp['y']],'boardTopDeltaMm':[dx,dy],'ownSideViewingDeltaMm':list(under),'padSha256':C(pad),'padShape':pad['shape'],'padDimensionsMm':{k:pad[k]for k in ['width','height','radius']if k in pad},'authoredPlanNet':plan.get(ref,{}).get('nets',{}).get('pin'+str(pin)),'primaryFunction':roles.get(ref,{}).get(pin)}
 assert set(rows)==set(range(1,count+1))
 if angle is not None:
  side_order(ref,rows,angle)
  try:side_order(ref,rows,(angle+180)%360)
  except AssertionError:neg.append({'reference':ref,'control':'opposite primary-reference orientation','rejected':True})
  else:raise AssertionError('opposite orientation accepted')
 if angle is not None and angle!=c.get('rotation',0):
  try:side_order(ref,rows,c.get('rotation',0))
  except AssertionError:neg.append({'reference':ref,'control':'raw native CPL angle misused as manufacturer drawing angle','rejected':True})
  else:raise AssertionError('raw native angle unexpectedly matched different primary reference')
 if c['layer']=='bottom':
  assert rows[1]['boardTopDeltaMm'][0]>0 and rows[1]['ownSideViewingDeltaMm'][0]<0;neg.append({'reference':ref,'control':'omit underside-view X mirror','rejected':rows[1]['boardTopDeltaMm'][0]!=rows[1]['ownSideViewingDeltaMm'][0]})
  odd=[rows[k]for k in range(1,101,2)];even=[rows[k]for k in range(2,101,2)];assert all(abs(x['boardTopDeltaMm'][1]-1.355)<1e-10 for x in odd)and all(abs(x['boardTopDeltaMm'][1]+1.355)<1e-10 for x in even);assert all(abs(odd[i]['boardTopXyMm'][0]-odd[i+1]['boardTopXyMm'][0]-.4)<1e-10 for i in range(49))
 out.append({'reference':ref,'primaryReference':references[ref],'exactMpn':mpn,'nativeComponentId':c['pcb_component_id'],'sourceComponentSha256':C(s),'pcbComponentSha256':C(c),'side':c['layer'],'centerBoardTopMm':c['center'],'rawNativeCplRotationDeg':c.get('rotation',0),'manufacturerTopDrawingEquivalentRotationCcwDeg':angle,'manufacturerTopDrawingReferenceOffsetFromNativeDeg':None if angle is None else(angle-c.get('rotation',0))%360,'factoryLibraryZeroAngleVerified':False,'nativePin1HintNotUsedAsAngleProof':c.get('pin1_location'),'pins':[rows[k]for k in sorted(rows)],'manufacturerReferenceScope':'Functional G/S/D diagram; numeric1/2/3 remain native convention'if ref=='Q_CARRIER_DISCHARGE'else('Reviewed three-page header drawing has no numbered electrical contact map; manufacturer-zero angle not inferred'if ref in ('J1','J2')else'Primary TOP-view pin-order orientation; not factory CPL zero')})
a.output.mkdir(parents=True,exist_ok=True);report={'nativeSha256':H(raw),'planSha256':H(pr),'producerSha256':H(Path(__file__).read_bytes()),'coordinateConvention':'Global board TOP X/Y; underside viewing is explicit local X reflection, not a CPL edit. Manufacturer equivalent angles are CCW from reviewed TOP drawings.','components':out,'controls':neg,'factoryOrientationApproved':False,'manufacturingApproval':False};(a.output/'placement-review.json').write_text(json.dumps(report,indent=2)+'\n')
with(a.output/'manufacturer-top-reference-proposal.csv').open('w',newline='')as f:
 w=csv.writer(f);w.writerow(['Reference','Exact MPN','Board side','Native X mm','Native Y mm','Raw native CPL deg','Primary TOP equivalent CCW deg','Primary-vs-native offset deg','Pin1 board-top X mm','Pin1 board-top Y mm','Pin1 board-top dx mm','Pin1 board-top dy mm','Factory zero verified','Primary PDF SHA256','Primary pages','Primary source URL','Interpretation'])
 for q in out:w.writerow([q['reference'],q['exactMpn'],q['side'],q['centerBoardTopMm']['x'],q['centerBoardTopMm']['y'],q['rawNativeCplRotationDeg'],q['manufacturerTopDrawingEquivalentRotationCcwDeg'],q['manufacturerTopDrawingReferenceOffsetFromNativeDeg'],*q['pins'][0]['boardTopXyMm'],*q['pins'][0]['boardTopDeltaMm'],False,q['primaryReference']['pdfSha256'],'/'.join(map(str,q['primaryReference']['pages'])),q['primaryReference']['url'],q['manufacturerReferenceScope']])
# Derived, source-bound pin atlas; package-body outlines are intentionally not inferred from land extents.
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="1450" viewBox="0 0 1100 1450"><rect width="1100" height="1450" fill="white"/><style>text{font-family:monospace;font-size:14px}.title{font-size:18px;font-weight:bold}</style><text x="35" y="30" class="title">MS7210 final4f actual pin atlas - factory zero UNVERIFIED</text>']
for i,q in enumerate(out):
 y=55+i*275;svg.append(f'<text x="35" y="{y+20}" class="title">{q["reference"]}: {q["exactMpn"]}</text><text x="35" y="{y+42}">Native {q["side"]} CPL {q["rawNativeCplRotationDeg"]} deg; primary TOP equivalent {str(q["manufacturerTopDrawingEquivalentRotationCcwDeg"])+" deg CCW" if q["manufacturerTopDrawingEquivalentRotationCcwDeg"] is not None else "UNVERIFIED"}</text>')
 for col,label,field in [(0,'GLOBAL BOARD TOP VIEW','boardTopDeltaMm'),(1,'VIEW FROM COMPONENT SIDE','ownSideViewingDeltaMm')]:
  cx=280+col*530;cy=y+160;pts=[p[field]for p in q['pins']];scale=min(430/max(1,max(x[0]for x in pts)-min(x[0]for x in pts)),145/max(1,max(x[1]for x in pts)-min(x[1]for x in pts)));svg.append(f'<text x="{cx-220}" y="{y+70}">{label}</text><path d="M{cx-10},{cy}h20 M{cx},{cy-10}v20" stroke="#888"/>')
  for p in q['pins']:
   x,yy=p[field];xx=cx+x*scale;yy=cy-yy*scale;pin=p['pin'];color='#b91c1c'if pin==1 else('#166534'if(q['reference']=='U_HDMI'and pin==65)else'#2563eb');svg.append(f'<circle cx="{xx:.3f}" cy="{yy:.3f}" r="{5 if pin==1 else 2.5}" fill="{color}"/>')
   if len(q['pins'])<=6 or pin in ([1,16,32,48,64,65]if q['reference']=='U_HDMI'else[1,2,16,17,32,33,48,49,64,65,99,100]):
    ox,oy=({1:(8,-10),16:(-35,0),32:(-25,8),48:(8,13),64:(8,8),65:(8,-5)}.get(pin,(6,-5)))if q['reference']=='U_HDMI'else(6,-5);svg.append(f'<text x="{xx+ox:.3f}" y="{yy+oy:.3f}">{pin}</text>')
 svg.append(f'<text x="35" y="{y+260}">All {len(q["pins"])} coordinates/IDs in placement-review.json; drawn pads schematic, not body/courtyard.</text>')
svg.append('</svg>');(a.output/'pin-atlas.svg').write_text(''.join(svg));print(json.dumps({'components':len(out),'boundPins':sum(len(q['pins'])for q in out),'controls':neg,'nativeUnchanged':H(raw)==report['nativeSha256']}))
