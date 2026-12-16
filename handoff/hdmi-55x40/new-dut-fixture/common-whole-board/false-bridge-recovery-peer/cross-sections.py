import gzip,json,pathlib,hashlib
from shapely.geometry import shape,LineString,Point
from shapely.ops import unary_union
ctx=json.loads(gzip.decompress(pathlib.Path('/workspace/hdmi-ms-common4f-context/ALL.json.gz').read_bytes()));cases=[('TX1','inner1',-8.1875,[-19.04,-18.915,-18.79],['HDMI0_TX1_P','HDMI0_TX1_N']),('TX0-SDA','inner3',-15.25,[-19.04,-18.915,-18.79],['HDMI_I2C_SDA','HDMI0_TX0_P'])];out=[]
def spans(g):
 if g.is_empty:return []
 if g.geom_type=='LineString':return [[min(p[1] for p in g.coords),max(p[1] for p in g.coords)]]
 if hasattr(g,'geoms'):return [v for q in g.geoms for v in spans(q)]
 return []
for label,layer,x,ys,nets in cases:
 geos={net:unary_union([shape(q['polygon']) for q in ctx['allLayerConductorContext'] if q['layer']==layer and q['net']==net]) for net in nets};line=LineString([(x,-19.1),(x,-18.7)]);sections={net:spans(g.intersection(line)) for net,g in geos.items()};lo=max(v[1] for v in sections[nets[0]]);hi=min(v[0] for v in sections[nets[1]]);assert hi>lo;quarter=[lo+(hi-lo)*.25,lo+(hi-lo)*.75]
 local=[]
 for y0,y1 in zip(ys,ys[1:]):
  m=(y0+y1)/2;local.append({'Ystart':y0,'Yend':y1,'edgeMidpointY':m,'nativeMidpointLabels':[net for net,g in geos.items() if g.covers(Point(x,m))]})
 ids=[{'nativeRecordId':q['nativeRecordId'],'net':q['net'],'kind':q['kind']} for q in ctx['allLayerConductorContext'] if q['layer']==layer and q['net'] in nets and shape(q['polygon']).intersects(line)]
 out.append({'case':label,'layer':layer,'Xmm':x,'nativeIntervalsYmm':sections,'nativeGapYmm':[lo,hi],'localNativeGapMm':hi-lo,'nativeGapMidpointYmm':(lo+hi)/2,'recommendAdditionalYGridPlanesInsideGapMm':quarter,'reason':'These quarter-gap planes bound an E_y segment with midpoint strictly in native air; existing gap-center node alone can join two PEC edges. Fresh native operator/topology required, not a complete repair guarantee.','actualPecEdgeMidpointNativeLabels':local,'nativeRecordsOnCrossSection':ids})
pathlib.Path('/workspace/hdmi-ms-mesh-peer/native-gap-cross-sections.json').write_text(json.dumps({'nativeSha256':ctx['nativeSha256'],'cases':out,'scope':'Read-only planar native cross-sections at actual false PEC bridges; no mesh/native modification'},indent=2)+'\n');print(json.dumps(out,indent=2))
