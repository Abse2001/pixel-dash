"""Display-only per-net board SVG from already frozen native-derived inputs.
No solver, CAM export, board edit or physical propagation claim.
"""
import collections,hashlib,html,json
from pathlib import Path
SRC=Path('/workspace/hdmi-baseline/handoff/hdmi-55x40/new-board-simulations/inputs4f')
OUT=Path(__file__).parent/'web/data';OUT.mkdir(parents=True,exist_ok=True)
cp=SRC/'copper.json';pp=SRC/'pads.json'
for path,expected in [(cp,'aef1c77b9f3a3d1ba2e05b4fff59ad0b66b769cf2bab120a3671b3fe99890d6a'),(pp,'298b260dad21c7f30c7cbee706f7e7f5f36d4a02fd2031739ad8c29a7bb97a25')]:
 assert hashlib.sha256(path.read_bytes()).hexdigest()==expected,'Frozen source mismatch: '+str(path)
c=json.loads(cp.read_bytes());pads=json.loads(pp.read_bytes())['pads']
netpaths=collections.defaultdict(lambda:collections.defaultdict(list))
for t in c['traces']:
 d='M'+'L'.join(f'{p["x"]:.4f},{p["y"]:.4f}'for p in t['pts'])
 netpaths[t['net']][t['layer'],round(t['w'],4)].append(d)
out=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="-21.5 -29 43 58" id="board-svg" role="img" aria-label="Original board trace, pad and via drawing rotated for portrait viewing; select an actual net">','<g id="board-geometry" transform="rotate(90)">','<rect x="-27.5" y="-20" width="55" height="40" rx=".7" fill="#202943" stroke="#768091" stroke-width=".15"/>','<g transform="scale(1,-1)">']
for net,layers in sorted(netpaths.items()):
 esc=html.escape(net,quote=True);out.append(f'<g class="net-path" data-net="{esc}" tabindex="0" role="button" aria-label="Select {esc}"><title>{esc}</title>')
 for (layer,w),paths in layers.items():
  d=''.join(paths);out.append(f'<path class="signal-trace" data-layer="{layer}" d="{d}" fill="none" stroke="#aab4df" stroke-width="{w}"/><path class="net-hit" data-layer="{layer}" d="{d}" fill="none" stroke="transparent" stroke-width=".55"/>')
 out.append('</g>')
for p in pads:
 if p['layer']not in('top','bottom'):continue
 out.append(f'<rect class="pad" data-layer="{p["layer"]}" x="{p["x"]-p["w"]/2:.4f}" y="{p["y"]-p["h"]/2:.4f}" width="{p["w"]:.4f}" height="{p["h"]:.4f}" rx=".025" fill="#b9a46a" opacity=".58"/>')
for v in c['vias']:out.append(f'<circle class="via" cx="{v["x"]:.4f}" cy="{v["y"]:.4f}" r="{v["d"]/2:.4f}" fill="#b9a46a" opacity=".35"/>')
out+=['</g></g>']
labels={'U1':'AM3354','U_DDR':'DDR3L','U_HDMI':'MS7210','U_PMIC':'PMIC','J1':'J1','J2':'J2'}
for ref,label in labels.items():
 ps=[p for p in pads if p.get('ref')==ref]
 if not ps:continue
 x=sum(p['y']for p in ps)/len(ps);y=sum(p['x']for p in ps)/len(ps)
 width=len(label)*.62+1.1
 out.append(f'<g class="board-part-label"><rect x="{x-width/2:.4f}" y="{y-.8:.4f}" width="{width:.3f}" height="1.7" rx=".2" fill="#111727" opacity=".85"/><text x="{x:.4f}" y="{y+.35:.4f}" text-anchor="middle" fill="#e5e7ef" font-size="1.15" font-family="Inter,sans-serif">{label}</text></g>')
out.append('</svg>');raw=''.join(out).encode();(OUT/'board.svg').write_bytes(raw)
r={'nativeSha256':'4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6','inputSha256':{str(p):hashlib.sha256(p.read_bytes()).hexdigest()for p in(cp,pp)},'sourceTraceSegments':len(c['traces']),'selectableRoutedNetGroups':len(netpaths),'boardSvgSha256':hashlib.sha256(raw).hexdigest(),'displayOnly':True,'scope':'Actual saved trace/pad/via coordinates; pads simplified rectangles, pours omitted, view rotated90degrees. Moving markers are illustrative route tracing, not fields, simulated traffic or a reconstructed ordered signal path.'};(OUT/'board-view-provenance.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
