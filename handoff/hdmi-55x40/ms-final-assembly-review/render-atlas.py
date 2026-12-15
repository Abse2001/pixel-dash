"""Raster preview of this packet's own static native pin SVG, using identical elements."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import argparse,xml.etree.ElementTree as E
p=argparse.ArgumentParser();p.add_argument('directory',type=Path);a=p.parse_args();root=E.fromstring((a.directory/'pin-atlas.svg').read_text());assert root.get('viewBox')=='0 0 1100 1450';im=Image.new('RGB',(1100,1450),'white');d=ImageDraw.Draw(im);font=ImageFont.truetype('DejaVuSansMono.ttf',14);bold=ImageFont.truetype('DejaVuSansMono-Bold.ttf',18)
for x in root:
 tag=x.tag.rsplit('}',1)[-1]
 if tag=='circle':
  xx,yy,rr=[float(x.get(k))for k in ['cx','cy','r']];d.ellipse((xx-rr,yy-rr,xx+rr,yy+rr),fill=x.get('fill'))
 elif tag=='text':d.text((float(x.get('x')),float(x.get('y'))),x.text or '',font=bold if x.get('class')=='title'else font,fill='black',anchor='ls')
im.save(a.directory/'pin-atlas.png')
