#!/usr/bin/env python3
"""Supplemental0.2mm NPTH-to-all-copper project screen, not an inferred universal supplier rule."""
import argparse,hashlib,json,sys
from pathlib import Path
from shapely.geometry import Point
p=argparse.ArgumentParser(description=__doc__);p.add_argument('native',type=Path);p.add_argument('module',type=Path);p.add_argument('--expected-native-sha256',required=True);a=p.parse_args();producer=a.module/'audit-native-dfm.py';src=producer.read_text();marker='mins={};counts=defaultdict(int);bad=[];tol=1e-6';assert src.count(marker)==1
original=sys.argv;sys.argv=[str(producer),str(a.native),str(a.module),'--expected-native-sha256',a.expected_native_sha256];env={'__file__':str(producer),'__name__':'native_primitive_loader'}
try:exec(compile(src.split(marker)[0],str(producer),'exec'),env)
finally:sys.argv=original
minimum={};findings=[];counts={};required=.2;tolerance=1e-6
for hole in (q for q in env['c'] if q['type']=='pcb_hole'):
 point=Point(hole['x']+env['cx'],hole['y']+env['cy'])
 for layer,objects in env['rows'].items():
  for obj in objects:
   gap=point.distance(obj['core'])-obj['radius']-hole['hole_diameter']/2;kind=obj['kind'];counts[kind]=counts.get(kind,0)+1
   row={'gapMm':gap,'hole':hole['pcb_hole_id'],'layer':layer,'kind':kind,'object':obj['id']}
   if kind not in minimum or gap<minimum[kind]['gapMm']:minimum[kind]=row
   if gap<required-tolerance:findings.append(row)
report={'nativeSha256':env['sha'],'checkerSha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'primitiveProducerSha256':hashlib.sha256(producer.read_bytes()).hexdigest(),'padGeometrySha256':env['PAD_GEOMETRY_SHA256'],'inputSha256':{n:hashlib.sha256((a.module/n).read_bytes()).hexdigest() for n in ['plan.json','routes.json']},'requiredProjectGapMm':required,'toleranceMm':tolerance,'minimumByCopperKind':minimum,'comparisonsByKind':counts,'findings':findings,'passed':not findings,'manufacturingApproval':False,'scope':__doc__,'limitations':['Uses actual native polygons/analytic primitive distances; tolerance and physical process variation remain separate.','Test-point pads omitted by the existing manufacturing convention; unsupported primitive types fail in the producer.','This supplemental project threshold is not supplier acceptance or manufacturing approval.']};print(json.dumps(report,indent=2));raise SystemExit(bool(findings))
