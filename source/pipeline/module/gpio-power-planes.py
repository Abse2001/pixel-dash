"""Incremental I/O power partition, entirely east of the immutable DDR reference region."""
from shapely.geometry import box,Polygon,Point

def partition(shapes, pending):
 if not pending.get('gpio'):return shapes
 fixed=box(-40.7,-100,100,100).union(box(-41.65,15.15,-40.7,16.75))
 hv2=box(-44.85,11.1,-43.15,12.0)
 for key,g in list(shapes.items()):
  if key[1]!='VDD_3V3':continue
  layer=key[0]
  io=g.difference(fixed.buffer(.1)).difference(hv2.buffer(.1))
  bank=g.intersection(hv2.buffer(-.1))
  shapes[key]=g.intersection(fixed.buffer(-.1))
  shapes[(layer,'GPIO_IO')]=io
  shapes[(layer,'PMIC_LDO2')]=shapes.get((layer,'PMIC_LDO2'),Polygon()).union(bank)
 # Reclassified original vias outside the lock require isolated pads in foreign supply planes.
 for v in pending['gpio']['changes']:
  x,y=v['x'],v['y']
  if x<=-45.9501 and 5.85<=y<=31.4:continue
  hole=Point(x,y).buffer(.275,quad_segs=16)
  for key in list(shapes):
   if key[1]!=v['newNet'] and (key[1] in ('VDD_3V3','GPIO_IO','PMIC_LDO2') if v['oldNet']=='VDD_3V3' else key[1]==v['oldNet']):shapes[key]=shapes[key].difference(hole)
 return shapes
