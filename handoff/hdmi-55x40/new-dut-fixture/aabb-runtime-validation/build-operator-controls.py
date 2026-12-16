"""Representative physical-model control, not a PCB candidate; does not launch EM."""
import pathlib,json,gzip,hashlib,copy
from xml.etree import ElementTree as E
import numpy as np
p=pathlib.Path('/workspace/hdmi-ms-aabb-runtime');parent=pathlib.Path('/workspace/hdmi-ms-grounded-air100-diff');raw=(parent/'deck.xml').read_bytes();root=E.fromstring(raw);props=root.find('.//Properties');idx=max(int(q.get('ID')) for q in props)+1;x=-21.024972;y=-16.299995
# Six concave slabs exercise every extrusion axis and signed height, away from port rods.
shape=[(0,0),(1.4,0),(1.4,.4),(.5,.4),(.5,1.4),(0,1.4)]
for axis in range(3):
 for negative in [False,True]:
  q=E.SubElement(props,'Metal',ID=str(idx),Name='control_axis_'+str(axis)+'_'+str(negative));idx+=1;pr=E.SubElement(q,'Primitives');h=-.035 if negative else .035
  if axis==0:base=(y-.7,.15);e=x-1.2-(.3 if negative else 0)
  elif axis==1:base=(.15,x-.7);e=y+1.2+(.3 if negative else 0)
  else:base=(x+.6,y+.5);e=.15+(.2 if negative else 0)
  poly=E.SubElement(pr,'LinPoly',Priority='10',NormDir=str(axis),Elevation=str(e),Length=str(h))
  for u,v in shape:E.SubElement(poly,'Vertex',X1=str(base[0]+u),X2=str(base[1]+v))
# A cut-out region represented by four separate copper rectangles, never filled.
q=E.SubElement(props,'Metal',ID=str(idx),Name='control_ring_with_cut');idx+=1;pr=E.SubElement(q,'Primitives')
for a,b,c,d in [(0,0,1.4,.2),(0,1.2,1.4,1.4),(0,.2,.2,1.2),(1.2,.2,1.4,1.2)]:
 poly=E.SubElement(pr,'LinPoly',Priority='10',NormDir='2',Elevation='-.3',Length='.03')
 for u,v in [(a,b),(c,b),(c,d),(a,d)]:E.SubElement(poly,'Vertex',X1=str(x-1.9+u),X2=str(y-1.9+v))
# Nonidentity transformed LinPoly must use the unchanged original candidate path.
q=E.SubElement(props,'Metal',ID=str(idx),Name='control_transformed_fallback');idx+=1;pr=E.SubElement(q,'Primitives');poly=E.SubElement(pr,'LinPoly',Priority='10',NormDir='2',Elevation='-.2',Length='.02');trans=E.SubElement(poly,'Transformation');E.SubElement(trans,'Translate',Argument='.1,.15,.02');E.SubElement(trans,'Rotate_Z',Argument='.2')
for u,v in [(0,0),(.5,0),(.5,.5),(0,.5)]:E.SubElement(poly,'Vertex',X1=str(x+1+u),X2=str(y-1+v))
# Large concave source polygon with native cuts, scaled only for this independent control.
source=pathlib.Path('/workspace/hdmi-ms-common4f-grounded-ep-full/deck.xml.gz');chosen=None;current=None
with gzip.open(source,'rb') as f:
 for event,v in E.iterparse(f,events=['start','end']):
  if event=='start' and v.tag in ['Metal','Material']:current=v.get('Name')
  if event=='end' and v.tag=='LinPoly':
   if current=='cu_inner2_SYSBOOT12' and len(v.findall('Vertex'))>1000:chosen=copy.deepcopy(v);break
   v.clear()
assert chosen is not None;vs=np.array([(float(v.get('X1')),float(v.get('X2'))) for v in chosen.findall('Vertex')]);lo=vs.min(axis=0);span=vs.max(axis=0)-lo;scaled=(vs-lo)/max(span)*1.2+np.array([x+.6,y-1.9]);q=E.SubElement(props,'Metal',ID=str(idx),Name='control_large_native_concavity');pr=E.SubElement(q,'Primitives');poly=E.SubElement(pr,'LinPoly',Priority='10',NormDir='2',Elevation='-.1',Length='.02')
for u,v in scaled:E.SubElement(poly,'Vertex',X1=format(u,'.17g'),X2=format(v,'.17g'))
newraw=E.tostring(root);sha=lambda b:hashlib.sha256(b).hexdigest();cases=[]
for mode in ['original','patched']:
 out=p/('operator-'+mode);out.mkdir();(out/'deck.xml').write_bytes(newraw);m={'deckSha256':sha(newraw),'parentGroundedAirDeckSha256':sha(raw),'largeNativePolygonVertices':len(vs),'controlLinPolyCount':len(root.findall('.//LinPoly')),'scope':'Allaxes/signedheight/concavity/cut/transformed fallback nativeoperator comparison only. No PCB or RFpass.','mode':mode};(out/'input.json').write_text(json.dumps(m,indent=2)+'\n');cases.append(m)
print(json.dumps(cases,indent=2))
