#!/usr/bin/env python3
"""Build an explicit routed 2x2 production panel from the reviewed exact4f export.

No unit copper or rotation changes. A documented PMIC carrier-only procurement
overlay are explicit below. Original export already omits four DNP paste sites.
Requires Python/Shapely; optional independent Gerbonara readback is separate.
"""
import argparse, collections, csv, gzip, hashlib, io, json, math, re, zipfile
from pathlib import Path
from shapely.geometry import box, Point, mapping
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
HAND = HERE.parent
H = lambda b: hashlib.sha256(b).hexdigest()
NATIVE = '4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6'
GERBER = '20440176411668adb043c991ee05dbdd0152232e2d82d7c59cec68e7001e1cf3'
NON_PRODUCTION = {'F_Fab.gbr','B_Fab.gbr'}
UNITS = [(f'P{1+r*2+c}', 39.5+c*57, 32+r*42) for r in range(2) for c in range(2)]
FIDS = [(5,5),(131,5),(5,101)]
TOOLS = [(15,5),(121,5),(15,101)]
args = argparse.ArgumentParser(description=__doc__)
args.add_argument('--native', type=Path, required=True)
args.add_argument('--output', type=Path, default=HERE/'generated')
a = args.parse_args(); out = a.output; out.mkdir(parents=True, exist_ok=True)
raw = a.native.read_bytes(); raw = gzip.decompress(raw) if raw[:2]==b'\x1f\x8b' else raw
assert H(raw)==NATIVE
native = json.loads(raw)
src = {r['source_component_id']:r for r in native if r['type']=='source_component'}
pcs = {r['pcb_component_id']:r for r in native if r['type']=='pcb_component'}
dnp = {cid for cid,c in pcs.items() if src[c['source_component_id']].get('manufacturer_part_number')=='DNP'}
assert {src[pcs[c]['source_component_id']]['name'] for c in dnp}=={'C_CM4_EN1V8','R_GPIO_1V8'}
omit = collections.defaultdict(set)
for r in native:
    if r['type']=='pcb_solder_paste' and r.get('pcb_component_id') in dnp:
        omit[r['layer']].add((round(r['x']*1e6),round(r['y']*1e6)))
assert sum(map(len,omit.values()))==4 and len(omit['top'])==4

archive = HAND/'ms-connector-paste/actual-export-4f2e/module-gerbers.zip'
assert H(archive.read_bytes())==GERBER
with zipfile.ZipFile(archive) as z: original = {n:z.read(n) for n in z.namelist()}
assert len(original)==17
assert '%FSLAX46Y46*%' in original['F_Cu.gbr'].decode()

def integer_coord(x):
    return str(round(x*1e6))

def translate_gbr(data, dx, dy, omissions=()):
    """Strict integer-coordinate translation; leave aperture/macro parameters alone."""
    lines = data.decode().splitlines(); moved=[]; removed=[]; coord_count=0
    assert lines[-1]=='M02*' and not any(l.startswith('%SR') for l in lines)
    first_coord=next(i for i,l in enumerate(lines) if re.match(r'^[XY][+-]?\d', l))
    first=1+max(i for i,l in enumerate(lines[:first_coord]) if l.startswith('%ADD'))
    # All definitions precede the first actual coordinate in this pinned export.
    assert not any(l.startswith(('%ADD','%AM')) for l in lines[first:])
    max_ap=max(map(int,re.findall(r'%ADD(\d+)',data.decode())))
    for l in lines[first:-1]:
        if l.startswith(('X','Y')):
            m=re.fullmatch(r'X([+-]?\d+)Y([+-]?\d+)D(0[123])\*',l)
            assert m is not None, l
            x,y,op=int(m[1]),int(m[2]),m[3]
            if (x,y) in omissions and op=='03':
                removed.append((x,y)); continue
            moved.append(f'X{x+round(dx*1e6)}Y{y+round(dy*1e6)}D{op}*');coord_count+=1
        else:
            assert not re.search(r'[XY][+-]?\d',l) or l.startswith(('G04','%')),l
            moved.append(l)
    assert set(removed)==set(omissions) and len(removed)==len(omissions)
    # SR must start before D selection/G36, never inside the first region.
    header=lines[:first]
    # Extra fiducial aperture is declared before any image data, not in SR.
    return header, moved, max_ap, dict(translatedCoordinateCommands=coord_count,omittedDnpFlashes=removed)

result={}; layer_receipts={}
for name,data in original.items():
    if name=='Edge_Cuts.gbr' or name in NON_PRODUCTION: continue
    if name.endswith('.drl'):
        s=data.decode().splitlines();assert s[-1]=='M30'
        start=next(i for i,l in enumerate(s) if re.match(r'^X[-+\d]',l))
        header=s[:start];body=s[start:-1]
        assert header.count('G90')==1
        header.remove('G90');header.insert(header.index('%'),'G90')
        assert all(re.fullmatch(r'X[+-]?\d+(?:\.\d+)?Y[+-]?\d+(?:\.\d+)?',l) for l in body)
        coords=[tuple(map(float,re.findall(r'[XY]([+-]?\d+(?:\.\d+)?)',l))) for l in body]
        assert len(coords)==(1027 if name=='drill-L1-L6.drl' else 4)
        if name=='drill_npth.drl':
            header.insert(header.index('%'),'T11C2.000000')
        lines=header[:]
        for uid,dx,dy in UNITS:
            lines.extend(f'X{x+dx:.4f}Y{y+dy:.4f}' for x,y in coords)
        if name=='drill_npth.drl':lines+=['T11']+[f'X{x:.4f}Y{y:.4f}' for x,y in TOOLS]
        result[name]=('\n'.join(lines+['M30'])+'\n').encode()
        layer_receipts[name]=dict(unitHoleCount=len(coords),panelUnitHoleCount=4*len(coords),additionalToolingHoles=3 if name=='drill_npth.drl' else 0)
        continue
    side={'F_Paste.gbr':'top','B_Paste.gbr':'bottom'}.get(name)
    if side:
        emitted={tuple(map(int,q)) for q in re.findall(r'^X([+-]?\d+)Y([+-]?\d+)D03\*$',data.decode(),re.M)}
        assert not (emitted & omit[side]), 'Original exporter must already suppress DNP paste'
    header,body,max_ap,receipt=translate_gbr(data,UNITS[0][1],UNITS[0][2])
    extra=[]
    diameter=1 if name in ('F_Cu.gbr','B_Cu.gbr') else 2 if name in ('F_Mask.gbr','B_Mask.gbr') else None
    if diameter:
        header.append(f'%ADD{max_ap+1}C,{diameter:.6f}*%')
        extra=['%LPD*%','%LR0*%',f'D{max_ap+1}*']+[f'X{integer_coord(x)}Y{integer_coord(y)}D03*' for x,y in FIDS]
    # Emit four flat literal images. This avoids relying on SR support in CAM
    # readers, including a detected empty-buffer bug in installed Gerbonara.
    assert any(l.startswith('%ADD10') for l in header)
    images=[]
    for uid,dx,dy in UNITS:
        h,b,ap,r=translate_gbr(data,dx,dy)
        images+=['G04 UNIT '+uid+'*','D10*','%LR0*%','%LPD*%','G01*']+b
    lines=header+images+extra+['M02*']
    result[name]=('\n'.join(lines)+'\n').encode()
    layer_receipts[name]=dict(sourceSha256=H(data),**receipt,literalCopies=4,stepRepeatUsed=False,pitchMm=[57,42],extraRailFiducials=3 if diameter else 0)

# Explicit material geometry: four original rectangles, outside rails and solid
# 6mm tabs. No mouse-bite holes or scores can intrude into original unit copper.
outer=box(0,0,136,106)
frame=outer.difference(box(10,10,126,96))
units=[box(dx-27.5,dy-20,dx+27.5,dy+20) for uid,dx,dy in UNITS]
tabs=[];tab_rows=[]
for uid,dx,dy in UNITS:
    x0,y0,x1,y1=dx-27.5,dy-20,dx+27.5,dy+20
    for label,g in [('left',box(x0-2,dy-3,x0,dy+3)),('right',box(x1,dy-3,x1+2,dy+3)),('bottom',box(dx-3,y0-2,dx+3,y0)),('top',box(dx-3,y1,dx+3,y1+2))]:
        tabs.append(g);tab_rows.append(dict(unit=uid,edge=label,solidWidthMm=6,bounds=list(g.bounds)))
material=unary_union([frame,*units,*tabs])
assert material.geom_type=='Polygon' and all(material.covers(u) for u in units)
voids=outer.difference(material)
# Round convex slot ends for a <=1.6mm router; this adds only sacrificial
# material outside the units. Final supported milling removes tabs flush.
voids=voids.intersection(voids.buffer(-.8,quad_segs=32).buffer(.8,quad_segs=32))
material=outer.difference(voids)
assert material.geom_type=='Polygon' and all(material.covers(u) for u in units)
assert voids.intersection(unary_union(units)).area<1e-10
assert all(material.contains(Point(x,y).buffer(1)) for x,y in FIDS+TOOLS)
assert all(Point(*f).distance(Point(*h))>=4 for f in FIDS for h in TOOLS)
polys=list(voids.geoms) if voids.geom_type=='MultiPolygon' else [voids]
contours=[list(outer.exterior.coords)]+[list(poly.exterior.coords) for poly in polys]
lines=['%FSLAX46Y46*%','%MOMM*%','%TF.FileFunction,Profile,NP*%','G04 ROUTED PANEL 136x106 NO V-SCORE; SOLID TABS; SUPPORT/MILL FLUSH AFTER ASSEMBLY*','%ADD10C,0.050000*%','%LPD*%','G01*','D10*']
for ring in contours:
    for i,(x,y) in enumerate(ring):lines.append(f'X{integer_coord(x)}Y{integer_coord(y)}D{2 if i==0 else 1:02}*')
result['Edge_Cuts.gbr']=('\n'.join(lines+['M02*'])+'\n').encode()

bom_path=HAND/'ms7210-minimal-clearance/exact-sourcing/assembly-overlay-replay/bom.csv'
cpl_path=bom_path.with_name('cpl-native-orientation-review.csv')
assert H(bom_path.read_bytes())=='fde5bc230da9ff4c07848cad46c8a2231bfc7b4e3b187a34322d77c840529c33'
assert H(cpl_path.read_bytes())=='6f20a97a698c5ccc577a609bcc5a9abea5a78dab82c88fe44446443bea87ab61'
bom=list(csv.DictReader(bom_path.open()));cpl=list(csv.DictReader(cpl_path.open()))
assert {r['Designator'] for r in bom}=={r['Designator'] for r in cpl} and len(bom)==len(cpl)==265
def csv_bytes(rows,fields):
    f=io.StringIO();w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader();w.writerows(rows);return f.getvalue().encode()
aliases=[];placements=[];groups=collections.defaultdict(list)
for uid,dx,dy in UNITS:
    for r in cpl:
        alias=r['Designator']+'_'+uid
        placements.append({'Designator':alias,'Mid X':f"{float(r['Mid X'])+dx:.8f}",'Mid Y':f"{float(r['Mid Y'])+dy:.8f}",'Layer':r['Layer'].title(),'Rotation':r['Rotation']})
        aliases.append(dict(panelDesignator=alias,unit=uid,nativeDesignator=r['Designator'],dxMm=dx,dyMm=dy))
    for r in bom:
        mpn,code=r['Manufacturer Part'],r['LCSC Part #']
        # Explicitly reviewed same-device packaging-only procurement overlay.
        if r['Designator']=='U_PMIC':
            assert mpn=='TPS65217DRSLR' and code=='C702315'
            mpn,code='TPS65217DRSLT','C544571'
        groups[mpn,code].append(r['Designator']+'_'+uid)
rows=[]
for (mpn,code),refs in sorted(groups.items()):
    package='VQFN-48 (RSL)' if mpn=='TPS65217DRSLT' else next(v['value'] for v in json.loads((HAND/'ms-populated-supplier-identity'/f'{code}-product.json').read_text())['additionalProperty'] if v['name']=='Package')
    for i in range(0,len(refs),200):rows.append({'Comment':mpn,'Designator':','.join(sorted(refs[i:i+200])),'Footprint':package,'LCSC Part #':code})
assert sum(len(r['Designator'].split(',')) for r in rows)==1060 and len(placements)==1060
assert set(r['Designator'] for r in placements)=={v for r in rows for v in r['Designator'].split(',')}
assert len({r['Designator'] for r in placements})==1060
(out/'BOM-PANEL.csv').write_bytes(csv_bytes(rows,['Comment','Designator','Footprint','LCSC Part #']))
(out/'CPL-PANEL.csv').write_bytes(csv_bytes(placements,['Designator','Mid X','Mid Y','Layer','Rotation']))
(out/'reference-map.json').write_text(json.dumps(aliases,indent=2)+'\n')
assert len(groups)==53
zip_path=out/'module-panel-routed-gerbers.zip'
with zipfile.ZipFile(zip_path,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for name,data in sorted(result.items()):
        zi=zipfile.ZipInfo(name,date_time=(2026,12,16,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;z.writestr(zi,data,compresslevel=9)
with zipfile.ZipFile(zip_path) as z:
    assert set(z.namelist())==set(original)-NON_PRODUCTION and z.testzip() is None
    assert all(z.read(n)==data for n,data in result.items())
panel=dict(nativeSha256=NATIVE,sourceGerberSha256=GERBER,panelMm=[136,106],unitMm=[55,40],units=[dict(unit=uid,translationMm=[dx,dy]) for uid,dx,dy in UNITS],pitchMm=[57,42],routingGapMm=2,railsMm=10,perimeterRoutingChannelMm=2,routeToolMaxDiameterMm=1.6,solidTabWidthMm=6,tabs=tab_rows,scoreLines=0,mouseBiteHoles=0,globalFiducialsBothFacesMm=FIDS,fiducialCopperDiameterMm=1,fiducialMaskDiameterMm=2,fiducialPaste=False,toolingNpthDiameterMm=2,toolingNpthMm=TOOLS,slotGeometry=mapping(voids),moduleMaterialUncut=True,tabRemoval='Supported final milling flush to original55x40 outline; no hand snapping/twisting, no Vscore or bore through unit copper',layerTranslationReceipts=layer_receipts,dnpNativePasteAlreadySuppressedByOriginalExporterPerUnit=4,newlyOmittedPasteFlashes=0,panelPlacements=1060,panelUniqueMpnPairs=53,sourceBomUnmodified=True,pmicProcurementOverlay='U_PMIC TPS65217DRSLR->TPS65217DRSLT same TPS65217D/RSL48, carrier quantity only; distinct C544571 replaces C702315 in assembly overlay. See procurement-overlay.json.',rawNativeAnglesRetained=True,machineLibraryPreviewApproved=False,physicalQualification=False)
(out/'panel-geometry.json').write_text(json.dumps(panel,indent=2)+'\n')
# A compact actual panel material/fiducial/tooling drawing, not an electrical view.
def svg_path(poly):
    def ring(coords):return 'M'+' L'.join(f'{x:.6f},{106-y:.6f}' for x,y in coords)+' Z'
    return ring(poly.exterior.coords)+' '+' '.join(ring(q.coords) for q in poly.interiors)
svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="-3 -8 142 120">','<rect x="-3" y="-8" width="142" height="120" fill="white"/>','<text x="0" y="-3" font-size="3">136×106 mm ROUTED 2×2 — original 55×40 mm units; no V-score</text>',f'<path d="{svg_path(material)}" fill="#d1d5db" fill-rule="evenodd" stroke="black" stroke-width=".1"/>']
for uid,dx,dy in UNITS:
    svg+=[f'<rect x="{dx-27.5}" y="{106-dy-20}" width="55" height="40" fill="none" stroke="#2563eb" stroke-dasharray="1 1" stroke-width=".1"/>',f'<text x="{dx-2}" y="{106-dy}" font-size="3">{uid}</text>']
for x,y in FIDS:svg.append(f'<circle cx="{x}" cy="{106-y}" r="1" fill="none" stroke="#16a34a" stroke-width=".15"/><circle cx="{x}" cy="{106-y}" r=".5" fill="#b7791f"/>')
for x,y in TOOLS:svg.append(f'<circle cx="{x}" cy="{106-y}" r="1" fill="white" stroke="black" stroke-width=".15"/>')
svg+=['<text x="0" y="111" font-size="2">Blue: final unit border; gray: sacrificial panel/solid tabs; gold: unpasted fiducials; white: Ø2 tooling.</text>','</svg>']
(out/'panel-drawing.svg').write_text('\n'.join(svg)+'\n')
manifest=dict(builderSha256=H(Path(__file__).read_bytes()),nativeSha256=NATIVE,sourceGerberSha256=GERBER,files={p.name:dict(bytes=p.stat().st_size,sha256=H(p.read_bytes())) for p in sorted(out.iterdir()) if p.is_file() and p.name not in ('manifest.json','readback.json')})
(out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps(dict(panel=list(panel['panelMm']),unitBoards=4,placements=1060,sourceNative=NATIVE,archiveBytes=zip_path.stat().st_size,archiveSha256=H(zip_path.read_bytes()),dnpPasteAlreadyAbsentPerUnit=4,newlyOmittedPaste=0,unrotatedUnitCopperPreservedByIntegerTranslation=True),indent=2))
