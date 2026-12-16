#!/usr/bin/env python3
"""Independent physical-primitive/CPL/profile readback of actual panel ZIP.
Requires Gerbonara/Shapely. Does not call/import the panel builder.
"""
import argparse,ast,collections,csv,dataclasses,gzip,hashlib,json,math,re,sys,warnings,zipfile
from pathlib import Path
from gerbonara import GerberFile,ExcellonFile
from shapely.geometry import box,LineString,Point,shape
from shapely.ops import polygonize
HERE=Path(__file__).resolve().parent;HAND=HERE.parent
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,default=HERE/'generated');p.add_argument('--context',type=Path,required=True);a=p.parse_args();out=a.output
H=lambda b:hashlib.sha256(b).hexdigest()
manifest=json.loads((out/'manifest.json').read_bytes())
assert manifest['nativeSha256']=='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6'
assert manifest['builderSha256']==H((HERE/'build-panel.py').read_bytes())
for n,e in manifest['files'].items():
    data=(out/n).read_bytes();assert H(data)==e['sha256'] and len(data)==e['bytes'],n
panel=out/'module-panel-routed-gerbers.zip';source=HAND/'ms-connector-paste/actual-export-4f2e/module-gerbers.zip'
assert H(source.read_bytes())=='20440176411668adb043c991ee05dbdd0152232e2d82d7c59cec68e7001e1cf3'
offsets=[('P1',39.5,32),('P2',96.5,32),('P3',39.5,74),('P4',96.5,74)]
fids={(5.,5.),(131.,5.),(5.,101.)};tools={(15.,5.),(121.,5.),(15.,101.)}
adapter=HAND/'exact-recovery/tools/audit-cam-lr.py';tree=ast.parse(adapter.read_bytes())
normalizer=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='normalize')
ns={'re':re,'events':[]};exec(compile(ast.Module(body=[normalizer],type_ignores=[]),str(adapter),'exec'),ns)
warnings.simplefilter('error',SyntaxWarning)
def clean(x):
    if isinstance(x,float):
        v=round(x,8);return 0.0 if v==0 else v
    if isinstance(x,dict):return {k:clean(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)):return [clean(v) for v in x]
    return x
def fingerprints(objects):
    counter=collections.Counter()
    for obj in objects:
        for prim in obj.to_primitives():
            s=json.dumps([type(prim).__name__,clean(dataclasses.asdict(prim))],sort_keys=True,separators=(',',':'))
            counter[H(s.encode())]+=1
    return counter
def locate(obj):
    (x0,y0),(x1,y1)=obj.bounding_box();return ((x0+x1)/2,(y0+y1)/2)
checks=[];layer_results=[]
with zipfile.ZipFile(source) as sz,zipfile.ZipFile(panel) as pz:
    assert set(pz.namelist())==set(sz.namelist())-{'F_Fab.gbr','B_Fab.gbr'} and pz.testzip() is None
    assert len(pz.namelist())==15
    for name in pz.namelist():
        if name=='Edge_Cuts.gbr':continue
        if name.endswith('.drl'):
            # The pinned original puts G90 after the header terminator. Retain
            # that known legacy warning only for source comparison; panel
            # output moves the same absolute-mode command into the header.
            with warnings.catch_warnings(record=True) as known:
                warnings.simplefilter('always',SyntaxWarning)
                orig=ExcellonFile.from_string(sz.read(name).decode())
            assert all('G90 header statement found after end of header' in str(w.message) for w in known)
            actual=ExcellonFile.from_string(pz.read(name).decode())
        else:
            orig=GerberFile.from_string(ns['normalize'](sz.read(name).decode()))
            actual=GerberFile.from_string(ns['normalize'](pz.read(name).decode()))
        wanted=fingerprints(orig.objects);buckets=collections.defaultdict(list);extra=[]
        for obj in actual.objects:
            x,y=locate(obj)
            if ((round(x,8),round(y,8)) in (tools if name=='drill_npth.drl' else fids)):
                extra.append(obj);continue
            uid,dx,dy=min(offsets,key=lambda t:(x-t[1])**2+(y-t[2])**2)
            obj.offset(-dx,-dy);buckets[uid].append(obj)
        for uid,dx,dy in offsets:
            assert fingerprints(buckets[uid])==wanted,(name,uid,'physical primitive mismatch')
        count=3 if name in ('F_Cu.gbr','B_Cu.gbr','F_Mask.gbr','B_Mask.gbr','drill_npth.drl') else 0
        assert len(extra)==count,(name,len(extra),count)
        if extra:
            target_centers=tools if name=='drill_npth.drl' else fids
            assert {tuple(map(lambda q:round(q,8),locate(o))) for o in extra}==target_centers
            diameter=2 if name in ('F_Mask.gbr','B_Mask.gbr','drill_npth.drl') else 1
            for o in extra:
                (x0,y0),(x1,y1)=o.bounding_box();assert abs(x1-x0-diameter)<1e-8 and abs(y1-y0-diameter)<1e-8
        layer_results.append(dict(member=name,sourceObjects=len(orig.objects),panelObjects=len(actual.objects),fourInverseTranslatedPrimitiveCountersEqual=True,extraRailObjects=count))
        print(name,'PASS',len(actual.objects),'objects',flush=True)
    edge=GerberFile.from_string(pz.read('Edge_Cuts.gbr').decode())
    lines=[LineString([(o.x1,o.y1),(o.x2,o.y2)]) for o in edge.objects]
    pieces=list(polygonize(lines));material=max(pieces,key=lambda q:q.area)
    assert material.bounds==(0,0,136,106) and material.is_valid
    for uid,dx,dy in offsets:
        assert material.covers(box(dx-27.5,dy-20,dx+27.5,dy+20)),uid
        # Test actual open perimeter channels, not just coverage of the boards:
        # full-edge rail bonding would satisfy coverage but prevent depaneling.
        for x,y,horizontal in [(dx-28.5,dy+10,False),(dx+28.5,dy+10,False),(dx+10,dy-21,True),(dx+10,dy+21,True)]:
            probe=box(x-(.1 if horizontal else .99999),y-(.99999 if horizontal else .1),x+(.1 if horizontal else .99999),y+(.99999 if horizontal else .1))
            assert material.intersection(probe).area<1e-10,(uid,'perimeter routing channel missing')
        for x,y in [(dx-28.5,dy),(dx+28.5,dy),(dx,dy-21),(dx,dy+21)]:
            assert material.contains(Point(x,y)),(uid,'solid tab missing')
    for x,y in tools|fids:assert material.contains(Point(x,y).buffer(1))
    assert not any('v-cut' in n.lower() or 'vscore' in n.lower() for n in pz.namelist())
checks+=['All14nonprofileproductionCAMfiles physical primitive readback equal four inverse-translated originals plus exactly specified rail objects; two optional legacyFabdrawings excluded from15memberproductionZIP','Actual routed profile is one connected136x106material body with closedcutouts, no unit material removed,16actualperimeterchannelprobes and16solidtabprobes pass, rail fiducials/tooling supported']

# This context was independently generated for the exact native; all layers,
# including via/trace envelopes, are included. Check the routed rather than
# inapplicable V-score edge rule against actual retained conductor polygons.
cr=gzip.decompress(a.context.read_bytes())
assert H(cr)=='3ef6c35a97954a011dcdc3f4c10eeee4eecfba746458b4d6007050f857cd3559'
ctx=json.loads(cr);assert ctx['nativeSha256']==manifest['nativeSha256']
minimum=None
for r in ctx['allLayerConductorContext']:
    b=shape(r['polygon']).bounds;clearance=min(b[0]+27.5,27.5-b[2],b[1]+20,20-b[3])
    if minimum is None or clearance<minimum['clearanceMm']:minimum=dict(clearanceMm=clearance,recordId=r['nativeRecordId'],layer=r['layer'],net=r['net'])
assert minimum['clearanceMm']>=.2
checks.append('All29698existingconductorprimitives meet nominal0.2mmroutededge clearance; no scores or mousebite bores')

base=HAND/'ms7210-minimal-clearance/exact-sourcing/assembly-overlay-replay'
bom=list(csv.DictReader((out/'BOM-PANEL.csv').open()));cpl=list(csv.DictReader((out/'CPL-PANEL.csv').open()))
original_cpl={r['Designator']:r for r in csv.DictReader((base/'cpl-native-orientation-review.csv').open())}
original_bom={r['Designator']:r for r in csv.DictReader((base/'bom.csv').open())}
refs=[v for r in bom for v in r['Designator'].split(',')]
assert len(refs)==len(set(refs))==len(cpl)==1060
assert set(refs)=={r['Designator'] for r in cpl}
assert max(len(r['Designator'].split(',')) for r in bom)<=200
for row in cpl:
    ref,uid=row['Designator'].rsplit('_',1);old=original_cpl[ref];_,dx,dy=next(u for u in offsets if u[0]==uid)
    assert abs(float(row['Mid X'])-dx-float(old['Mid X']))<1e-7 and abs(float(row['Mid Y'])-dy-float(old['Mid Y']))<1e-7
    assert row['Layer'].lower()==old['Layer'] and float(row['Rotation'])==float(old['Rotation'])
for row in bom:
    for alias in row['Designator'].split(','):
        ref,uid=alias.rsplit('_',1);old=original_bom[ref]
        expected=('TPS65217DRSLT','C544571') if ref=='U_PMIC' else (old['Manufacturer Part'],old['LCSC Part #'])
        assert (row['Comment'],row['LCSC Part #'])==expected
checks.append('All1060BOM/CPLrefs unique/match; allcoordinates/sides/anglesinversemap to265canonicalplacements; only4PMICcarrier/codes explicitly overlaid; BOMrowmax200')
receipt=dict(passed=True,panelArchiveSha256=H(panel.read_bytes()),nativeSha256=manifest['nativeSha256'],checkerSha256=H(Path(__file__).read_bytes()),contextSha256=H(cr),contextConductorPrimitives=len(ctx['allLayerConductorContext']),minimumRoutedEdgeCu=minimum,panelMm=[136,106],unitBoardCount=4,placements=1060,profileMaterialConnected=True,unitCopperPrimitiveComparisonsPassed=True,checks=checks,layers=layer_results,physicalQualification=False,machineLibraryPreviewApproved=False,manufactureOrOrderAuthorized=False)
(out/'readback.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({k:v for k,v in receipt.items() if k!='layers'},indent=2))
