#!/usr/bin/env python3
"""Read-only native4f/BOM/CPL placement witness. No factory angle conversion."""
import argparse, collections, copy, csv, gzip, hashlib, html, json, math
from pathlib import Path

NATIVE = '4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6'
H=lambda b:hashlib.sha256(b).hexdigest()
p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,required=True);p.add_argument('--native',type=Path,required=True);p.add_argument('--output',type=Path,required=True);args=p.parse_args()
out=args.output;out.mkdir(parents=True,exist_ok=True); hand=args.repo/'handoff/hdmi-55x40'
idx=json.loads((hand/'original-ms-order-packet/file-index.json').read_text())
for entry in idx['files']:
    data=(hand/entry['relativeToHandoff']).read_bytes()
    assert H(data)==entry['sha256'] and len(data)==entry['bytes'],entry
raw=args.native.read_bytes();raw=gzip.decompress(raw) if raw[:2]==b'\x1f\x8b' else raw
assert H(raw)==NATIVE
r=json.loads(raw); src={x['source_component_id']:x for x in r if x['type']=='source_component'}
sc={x['name']:x for x in src.values()}; pc={src[x['source_component_id']]['name']:x for x in r if x['type']=='pcb_component'}
sp={x['source_port_id']:x for x in r if x['type']=='source_port'}
pp=collections.defaultdict(list); pads=collections.defaultdict(list); paste=collections.Counter()
for x in r:
    if x['type']=='pcb_port':pp[x['pcb_component_id']].append(x)
    if x['type']=='pcb_smtpad':pads[x['pcb_component_id']].append(x)
    if x['type']=='pcb_solder_paste':paste[x.get('pcb_component_id')]+=1
bom=list(csv.DictReader((hand/idx['files'][1]['relativeToHandoff']).open()))
cpl=list(csv.DictReader((hand/idx['files'][2]['relativeToHandoff']).open()))
def check(rows):
    assert len(rows)==len({x['Designator'] for x in rows})==265
    assert {x['Designator'] for x in rows}=={x['Designator'] for x in bom}
    for row in rows:
        c=pc[row['Designator']]
        assert c['layer']==row['Layer']
        assert abs(c['center']['x']-float(row['Mid X']))<1e-10
        assert abs(c['center']['y']-float(row['Mid Y']))<1e-10
        assert abs(c.get('rotation',0)-float(row['Rotation']))<1e-10
check(cpl)
controls=[]
for field,value in [('Designator','NOT_A_REF'),('Mid X','0.1'),('Layer','bottom'),('Rotation','180')]:
    wrong=copy.deepcopy(cpl);wrong[0][field]=value
    try:check(wrong)
    except (AssertionError,KeyError):controls.append({'wrongField':field,'rejected':True})
    else:raise AssertionError('audit accepted wrong '+field)
assert len(bom)==len({x['Designator'] for x in bom})==265
for row in bom:
    assert row['Manufacturer Part']==sc[row['Designator']]['manufacturer_part_number']
pop={x['Designator'] for x in bom}; bm={x['Designator']:x for x in bom}
old=json.loads((hand/'ms-final-assembly-review/placement-review.json').read_text())
assert old['nativeSha256']==NATIVE
reviewed={x['reference']:x for x in old['components']}
bga=json.loads((hand/'original-ms-bga-orientation-review/review.json').read_text());assert bga['nativeSha256']==NATIVE
critical={ref for ref in pop if ref.startswith(('U','J','Q','Y','D'))}
def anchor(ref):
    c=pc[ref]; candidates=[x for x in pp[c['pcb_component_id']] if sp[x['source_port_id']].get('pin_number')==1]
    assert len(candidates)==1,ref
    q=candidates[0];s=sp[q['source_port_id']]
    matching=[x for x in pads[c['pcb_component_id']] if x.get('pcb_port_id')==q['pcb_port_id']]
    assert len(matching)==1,(ref,matching)
    return q,s,matching[0]
columns=['ref','mpn','supplier_code','side','center_x_board_top_mm','center_y_board_top_mm','raw_native_cpl_deg','pin1_source_name','pin1_source_hints','pin1_x_board_top_mm','pin1_y_board_top_mm','pin1_x_own_side_view_mm','pin1_y_own_side_view_mm','pin1_pad_id','source_port_id','pcb_port_id','primary_orientation_scope','manufacturer_top_equivalent_ccw_deg','primary_minus_native_deg','factory_library_zero_verified','critical_review']
rows=[]
for ref in sorted(pop):
    c=pc[ref];q,s,pad=anchor(ref);rv=reviewed.get(ref)
    scope='Native pin1 witness only; primary package mark/polarity not requalified in this packet'
    angle=offset=''
    if rv:
        scope=rv['manufacturerReferenceScope'];angle=rv['manufacturerTopDrawingEquivalentRotationCcwDeg'];offset=rv['manufacturerTopDrawingReferenceOffsetFromNativeDeg']
        pin=rv['pins'][0]; assert pin['boardTopXyMm']==[q['x'],q['y']] and pin['padId']==pad['pcb_smtpad_id']
    if ref in ('U1','U_DDR'):scope='Existing primary420-ball TOP/A1 review reused; factory library zero remains unknown'
    rows.append(dict(zip(columns,[ref,bm[ref]['Manufacturer Part'],bm[ref]['LCSC Part #'],c['layer'],c['center']['x'],c['center']['y'],c.get('rotation',0),s['name'],'|'.join(s.get('port_hints',[])),q['x'],q['y'],-q['x'] if c['layer']=='bottom' else q['x'],q['y'],pad['pcb_smtpad_id'],s['source_port_id'],q['pcb_port_id'],scope,angle,offset,False,ref in critical])))
def writecsv(name,cols,data):
    with(out/name).open('w',newline='')as f:
        w=csv.DictWriter(f,fieldnames=cols);w.writeheader();w.writerows(data)
writecsv('placement-review.csv',columns,rows)
writecsv('critical-pin1-review.csv',columns,[x for x in rows if x['critical_review']])
excluded=[]
for ref in sorted(set(pc)-pop):
    c=pc[ref];excluded.append({'ref':ref,'native_mpn':sc[ref].get('manufacturer_part_number',''),'side':c['layer'],'manufactured_smt_land_count':len(pads[c['pcb_component_id']]),'stencil_aperture_count':paste[c['pcb_component_id']],'reason':'DNP MPN' if sc[ref].get('manufacturer_part_number')=='DNP' else 'TP excluded from assembly BOM/CPL; physical access requires separate qualification'})
writecsv('excluded-native-records.csv',list(excluded[0]),excluded)
def E(x):return html.escape(str(x),quote=True)
def padsvg(p,xy,scale=1,mirrored=False):
    x,y=xy; title=f'<title>{E(p["pcb_smtpad_id"])}, native ({p["x"]:.6f},{p["y"]:.6f}) mm</title>'
    if p['shape']=='circle':return f'<circle cx="{x}" cy="{y}" r="{p["radius"]*scale}" fill="#b87b24">{title}</circle>'
    w,h=p['width']*scale,p['height']*scale;rot=p.get('ccw_rotation',0)*(1 if mirrored else -1)
    rx=min(w,h)/2 if p['shape']=='rotated_pill' else 0
    return f'<rect x="{x-w/2}" y="{y-h/2}" width="{w}" height="{h}" rx="{rx}" transform="rotate({rot} {x} {y})" fill="#b87b24">{title}</rect>'
for side in ['top','bottom']:
    mirror=side=='bottom'; members=[ref for ref in sorted(pop) if pc[ref]['layer']==side]
    xy=lambda x,y:(37.5+(-x if mirror else x),31-y)
    svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1500" height="1200" viewBox="0 0 75 60"><rect width="75" height="60" fill="white"/>',f'<text x="3" y="3" font-size="1.1">Native4f {side.upper()} assembly witness — {"viewed from underside, X reflected" if mirror else "global board TOP"}</text>','<text x="3" y="5" font-size=".65">mm; native center (0,0); X right/Y up in TOP; pads and holes only, no inferred package bodies</text>',f'<rect x="10" y="11" width="55" height="40" fill="#f8fafc" stroke="#111" stroke-width=".12"/>']
    for h in [x for x in r if x['type']=='pcb_hole']:
        x,y=xy(h['x'],h['y']);svg.append(f'<circle cx="{x}" cy="{y}" r="{h["hole_diameter"]/2}" fill="white" stroke="#444" stroke-width=".06"/>')
    for ref in members:
        c=pc[ref]
        for p in pads[c['pcb_component_id']]:svg.append(padsvg(p,xy(p['x'],p['y']),mirrored=mirror))
        q,s,pad=anchor(ref);x,y=xy(q['x'],q['y']);rad=max(.15,pad.get('radius',min(pad.get('width',.3),pad.get('height',.3))/2))+.06
        svg.append(f'<circle cx="{x}" cy="{y}" r="{rad}" fill="none" stroke="#bd1622" stroke-width=".045"><title>{E(ref)} pin1/{E(s["name"])}; native R{c.get("rotation",0)}; factory zero unverified</title></circle>')
        x,y=xy(c['center']['x'],c['center']['y']);svg.append(f'<text x="{x}" y="{y-.2}" font-size="{.43 if ref in critical else .29}" text-anchor="middle" fill="{chr(35)+"142b58" if ref in critical else chr(35)+"444"}">{E(ref)}<title>{E(bm[ref]["Manufacturer Part"])}; raw native R{c.get("rotation",0)}</title></text>')
    svg += [f'<text x="3" y="54" font-size=".65">{len(members)} populated refs. Red ring = native pin1/A1; electrical pad identity, not a photographed component mark.</text>','<text x="3" y="55.5" font-size=".65">BOM/CPL exclusions are omitted; inspect excluded-native-records.csv. No vendor angle conversion applied.</text>',f'<text x="3" y="57" font-size=".55">Native SHA256 {NATIVE}</text>','</svg>']
    (out/f'{side}-assembly-witness.svg').write_text(''.join(svg))
# Native close-ups for every orientation-sensitive ref, viewed from the part side.
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="2100" viewBox="0 0 1600 2100"><rect width="1600" height="2100" fill="white"/><style>text{font-family:monospace;font-size:12px}</style><text x="20" y="25">All 28 critical native pin1 witnesses — own-side view; panel scales differ; factory library zero UNVERIFIED</text>']
for i,ref in enumerate(sorted(critical)):
    c=pc[ref];under=c['layer']=='bottom';ps=pads[c['pcb_component_id']];cx,cy=200+(i%4)*400,155+(i//4)*290
    # Include real pad envelope extents. No package outline inferred.
    extent=max(max(abs(p['x']-c['center']['x'])+p.get('width',2*p.get('radius',0))/2,abs(p['y']-c['center']['y'])+p.get('height',2*p.get('radius',0))/2)for p in ps)
    scale=min(40,85/max(extent,.1))
    def closexy(x,y):return(cx+(-1 if under else 1)*(x-c['center']['x'])*scale,cy-(y-c['center']['y'])*scale)
    svg.append(f'<text x="{cx-185}" y="{cy-110}">{E(ref)} {c["layer"].upper()} raw R{c.get("rotation",0)}</text><text x="{cx-185}" y="{cy-94}">{E(bm[ref]["Manufacturer Part"])}</text>')
    for pad in ps:svg.append(padsvg(pad,closexy(pad['x'],pad['y']),scale,under))
    q,s,pad=anchor(ref);x,y=closexy(q['x'],q['y']);svg.append(f'<circle cx="{x}" cy="{y}" r="7" fill="none" stroke="#bd1622" stroke-width="2"/><text x="{cx-185}" y="{cy+125}">1/{E(s["name"])} @ TOP({q["x"]:.6f},{q["y"]:.6f})</text>')
    if ref.startswith('D'):svg.append(f'<text x="{cx-185}" y="{cy+141}">native hints: {E("|".join(s.get("port_hints",[])))}</text>')
svg.append('</svg>');(out/'critical-native-pin1-atlas.svg').write_text(''.join(svg))
# Independently read the actual BGA copper dimensions/count/pitch, not footprint metadata.
bga_measure=[]
for ref,want_d,want_n in [('U1',.3599942,324),('U_DDR',.3940048,96)]:
    ps=pads[pc[ref]['pcb_component_id']];assert len(ps)==want_n and all(p['shape']=='circle' and abs(2*p['radius']-want_d)<1e-10 for p in ps)
    # Every adjacent occupied lattice coordinate is .8mm or an integer multiple.
    xs=sorted({round(x['x'],6)for x in ps});ys=sorted({round(x['y'],6)for x in ps})
    for seq in [xs,ys]:assert all(abs((b-a)/.8-round((b-a)/.8))<.0003 for a,b in zip(seq,seq[1:]))
    q,s,_=anchor(ref);bga_measure.append({'ref':ref,'landCount':len(ps),'circularCopperDiameterMm':want_d,'pitchMm':.8,'A1BoardTopMm':[q['x'],q['y']],'primaryTopAuditReused':True,'factoryZeroKnown':False})
height=json.loads((hand/'original-ms-bottom-height-closure/actual4f-height-binding.json').read_text());assert height['nativeSha256']==NATIVE
assert len(height['physicalRows'])==148 and {x['ref']for x in height['physicalRows']}=={x['Designator']for x in cpl if x['Layer']=='bottom'}
for x in height['physicalRows']:
    assert x['mpn']==bm[x['ref']]['Manufacturer Part'] and x['centerMm']==pc[x['ref']]['center']
summary={'nativeSha256':NATIVE,'actualIndexedFilesHashVerified':len(idx['files']),'nativeComponentRecords':len(pc),'populatedBomCount':len(bom),'populatedCplCount':len(cpl),'duplicateRefs':False,'allBomCplRefSetsEqual':True,'all265NativeCplCoordinatesSidesAnglesEqual':True,'all265BomMpnsEqualNative':True,'all265Pin1PortsBindActualLands':True,'populatedBySide':dict(collections.Counter(x['Layer']for x in cpl)),'excludedRecords':len(excluded),'criticalPin1Witnesses':len(critical),'existingFivePartPrimaryOrdinalReviewReused':True,'existingTwoBgaPrimaryTopReviewReused':True,'bgaActualCopper':bga_measure,'all148BottomHeightRowsBoundToCurrentBomAndCenters':True,'bottomNonConnectorPackageMaxMm':height['knownBottomNonConnectorPackageMaximumMm'],'nominal1_5mmMatingBudgetBeforeTolerancesMm':height['nominalPlanarCarrier1_5mmRemainingBeforeOtherTolerancesMm'],'guaranteedMating':False,'wrongCplControls':controls,'nativeCplBomModified':False,'factoryLibraryZerosVerified':False,'factoryAssemblyReleaseApproved':False}
(out/'review-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
manifest={str(p.relative_to(out)):{'bytes':p.stat().st_size,'sha256':H(p.read_bytes())}for p in sorted(out.rglob('*'))if p.is_file() and p!=out/'manifest.json' and not any(part.startswith('.') for part in p.relative_to(out).parts)}
(out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');print(json.dumps(summary,indent=2))
