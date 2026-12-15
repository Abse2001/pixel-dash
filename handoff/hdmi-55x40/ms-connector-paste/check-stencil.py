#!/usr/bin/env python3
import collections,gzip,hashlib,json,math,sys
from pathlib import Path
p=Path(sys.argv[1]);raw=p.read_bytes();raw=gzip.decompress(raw)if raw[:2]==b'\x1f\x8b'else raw
b=json.loads(raw);names={x['source_component_id']:x['name']for x in b if x['type']=='source_component'};pcs={x['pcb_component_id']:names[x['source_component_id']]for x in b if x['type']=='pcb_component'};rows=[]
for x in b:
 if x['type']!='pcb_solder_paste':continue
 shape=x['shape']
 if shape=='circle':r=x['radius'];area=math.pi*r*r;perimeter=2*math.pi*r;minimum=2*r
 elif shape in ('rect','rotated_rect'):w,h=x['width'],x['height'];area=w*h;perimeter=2*(w+h);minimum=min(w,h)
 elif shape=='rotated_pill':w,h=x['width'],x['height'];d=min(w,h);length=max(w,h)-d;area=d*length+math.pi*d*d/4;perimeter=2*length+math.pi*d;minimum=d
 else:raise ValueError(shape)
 rows.append({'id':x['pcb_solder_paste_id'],'reference':pcs[x['pcb_component_id']],'shape':shape,'areaMm2':area,'perimeterMm':perimeter,'minimumDimensionMm':minimum,'maxThicknessForAreaRatio066Mm':area/perimeter/.66,'areaRatioByThicknessUm':{str(t):area/perimeter/(t/1000)for t in(80,100,120)}})
sortedrows=sorted(rows,key=lambda x:x['maxThicknessForAreaRatio066Mm']);r={'nativeSha256':hashlib.sha256(raw).hexdigest(),'scope':'Analytical ideal aperture dimensions only. 0.66 area ratio is an engineering process screen, not a manufacturer acceptance limit. No writer/print/fillet measurement implied.','apertures':len(rows),'shapes':dict(collections.Counter(x['shape']for x in rows)),'minimum':sortedrows[0],'below066ByThicknessUm':{str(t):sum(x['areaRatioByThicknessUm'][str(t)]<.66 for x in rows)for t in(80,100,120)},'rows':rows};print(json.dumps(r,indent=2))
