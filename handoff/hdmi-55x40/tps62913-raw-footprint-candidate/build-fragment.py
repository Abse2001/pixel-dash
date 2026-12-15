#!/usr/bin/env python3
"""Source/placement candidate from independent RPU reference, no native writes."""
import pathlib,json,hashlib
root=pathlib.Path(__file__).parent
refbytes=(root/'inputs/reference-contract.json').read_bytes();assert hashlib.sha256(refbytes).hexdigest()=='8e28010b76a4ba08888e401c2a7da4c20e99568afe3eb5d86d4e3978924ef22b'
ref=json.loads(refbytes);assert ref['couponSha256']=='2bb9308a951bde7332ece0fa248e6805fd828ed423d12cc09172549a43bf3818'
primitiveBytes=(root/'component-primitives.py').read_bytes();assert hashlib.sha256(primitiveBytes).hexdigest()=='57a12928870bb977e6c7c13760e369210dd777bef18917df24eb2fcae131a40a'
source=primitiveBytes.decode().replace('__PART_','raw62913_');exec(compile(source,'component-primitives','exec'))
functions={1:('EN_SYNC','GPIO_IO'),2:('SW','RAW_62913_SW'),3:('VO','CM4_3V3'),4:('PGND','GND'),5:('PG',None),6:('VIN','VIN_5V'),7:('PSNS','GND'),8:('NR_SS','RAW_62913_NR'),9:('FB','RAW_62913_FB'),10:('S_CONF','VIN_5V')}
pads=[]
for pin,(func,netname) in functions.items():
 land=ref['canonicalTopLands'][str(pin)];assert ref['pins'][str(pin)]==func;pads.append((pin,func,*land['centerMm'],land['widthMm'],land['heightMm'],netname))
comp('U_RAW_62913','TPS62913RPUR',-20.5,15.4,'top',[2.1,2.1],pads)
for q in records:
 if q['type']=='pcb_smtpad':q['corner_radius']=ref['cornerRadiusMm'];q['soldermask_margin']=ref['maskMarginMm']
comp('L_RAW_62913','TFM201610ALM-2R2MTAA',-17.9,16.5,'top',[2.2,1.8],[(1,'SW',-.9,0,.6,1.6,'RAW_62913_SW'),(2,'OUT',.9,0,.6,1.6,'CM4_3V3')],'simple_inductor',2.2e-6)
passive2('C_RAW_62913_IN','CL31B226KPHNNNE',-23.,12.4,'top','VIN_5V','GND',22e-6,'1206',True,True)
passive2('C_RAW_62913_HF','CL05B104KO5NNNC',-22.25,14.8,'top','VIN_5V','GND',100e-9,cap=True,vertical=True)
for name,x,y in [('A',-15.1,18.5),('B',-10.7,18.5),('C',-15.1,14.4),('D',-10.7,14.4)]:passive2('C_RAW_62913_OUT_'+name,'CL31B226KPHNNNE',x,y,'top','CM4_3V3','GND',22e-6,'1206',True)
passive2('C_RAW_62913_NR','CL10B105KA8NNNC',-21.,12.,'top','RAW_62913_NR','GND',1e-6,'0603',True)
# Exact capacitor package body is1.70x.90, unlike generic primitive1.80x1.0.
for q in records:
 if q['type']=='pcb_component' and q['source_component_id'].endswith('C_RAW_62913_NR'):q['width']=1.7;q['height']=.9;locations['C_RAW_62913_NR']['bodyMaxMm']=[1.7,.9]
passive2('R_RAW_62913_UP','TNPW040231K2BEED',-20.4,13.4,'top','CM4_3V3','RAW_62913_FB',31200)
passive2('R_RAW_62913_DN','TNPW040210K0BEED',-19.1,13.4,'top','RAW_62913_FB','GND',10000)
# Reverse IN/NR: live node nearer the IC, actual lands rotate withmetadata.
for q in records:
 if q['type']=='pcb_component' and q['source_component_id'].endswith('C_RAW_62913_IN'):q['rotation']=270
for name in ['C_RAW_62913_NR','C_RAW_62913_HF']:
 pc=next(q for q in records if q['type']=='pcb_component' and q['source_component_id'].endswith('_'+name));pc['rotation']=90 if name=='C_RAW_62913_HF' else 180
 for q in records:
  if q.get('pcb_component_id')==pc['pcb_component_id'] and 'x'in q:q['x']=2*pc['center']['x']-q['x'];q['y']=2*pc['center']['y']-q['y']
for q in records:
 if q['type']=='source_component':q['source_group_id']='source_group_0'
 if q['type']=='source_net':q['member_source_group_ids']=['source_group_0']
raw=json.dumps(records,separators=(',',':')).encode();(root/'raw62913.fragment.json').write_bytes(raw)
retire=json.loads((root.parent/'raw-buck-x7r22-candidate/retire-names.json').read_text());(root/'retire-names.json').write_text(json.dumps(retire,indent=2)+'\n')
out=dict(kind='UNROUTED_INTERNAL_RAW_TPS62913_PLACEMENT_PROPOSAL',fragmentSha256=hashlib.sha256(raw).hexdigest(),referenceContractSha256=hashlib.sha256(refbytes).hexdigest(),referenceCouponSha256=ref['couponSha256'],sourceContractSha256=hashlib.sha256((root.parent/'fixed-frequency-raw-review/tps62913-source-contract.json').read_bytes()).hexdigest(),parts=locations,pinCount=10,extraEpOrPin11=False,inductorSemanticsExplicit=True,sourcePortNetsMustBindGlobally=True,retireBothOldBuckCohortsBeforeUse=retire,noNativeCopperWritten=True,allPasteOmittedForSoleExporterReview=True,rpuRoundedCuAndMaskCopiedFromIndependentReference=True,physicalPass=False,manufacturingApproval=False)
(root/'fragment-contract.json').write_text(json.dumps(out,indent=2)+'\n');print(out['fragmentSha256'])
