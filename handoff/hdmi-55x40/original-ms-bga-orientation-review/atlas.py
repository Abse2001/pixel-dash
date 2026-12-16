import json,html
from pathlib import Path
p=Path('/workspace/hdmi-ms-bga-review');r=json.loads((p/'review.json').read_text());ram={q['ball']:q for q in r['ramPrimary96BallRoleAudit']};cpu=json.load(open('/workspace/hdmi-baseline/source/pipeline/module/cm4/am3354-balls.json'))
for name in ['U1','U_DDR']:
 c=r['placements'][name]['center'];W,H=(15.1,15.1)if name=='U1'else(14.1,8.1);scale=30;ox,oy=350,320;items=[f'<svg xmlns="http://www.w3.org/2000/svg" width="700" height="650"><rect width="700" height="650" fill="white"/><text x="30" y="25" font-size="19">{name} — actual4f TOP / schematic atlas</text><text x="30" y="47" font-size="11">Native source/pad labels; no factory CPL zero-angle or physical assembly approval</text><rect x="{ox-W*scale/2}" y="{oy-H*scale/2}" width="{W*scale}" height="{H*scale}" fill="#f4f6f7" stroke="#444"/>']
 for g in r['all420PadCoordinatesAndSourceNamesMatched']:
  if g['ref']!=name:continue
  ball=g['ball'];f=cpu[ball]if name=='U1'else ram[ball]['primaryFunction'];x=ox+(g['actualXYmm'][0]-c['x'])*scale;y=oy-(g['actualXYmm'][1]-c['y'])*scale
  color='#888'if f.startswith('VSS')else'#d35a5a'if f.startswith('VDD')else'#bd8500'if'DQ'in f else'#427fa8'
  items.append(f'<circle cx="{x}" cy="{y}" r="4.8" fill="{color}"><title>{html.escape(ball+": "+f+" "+g["padId"])}</title></circle><text x="{x}" y="{y+11}" font-size="7" text-anchor="middle">{ball}</text>')
  if ball=='A1':items.append(f'<rect x="{x-8}" y="{y-8}" width="16" height="16" fill="none" stroke="red" stroke-width="2"/><text x="{x+12}" y="{y-10}" fill="red" font-size="13">A1</text>')
 items.append('<text x="30" y="620" font-size="12">Hover each ball for primary function. Body outline is reference envelope, not a photograph.</text></svg>');(p/(name+'-top-atlas.svg')).write_text(''.join(items))
