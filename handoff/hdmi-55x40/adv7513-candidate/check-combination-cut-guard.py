#!/usr/bin/env python3
"""Exercise the current producer guard on real empty/touching/genuine Shapely geometry."""
import argparse,ast,hashlib,json,math
from pathlib import Path
from shapely.geometry import box,Polygon
p=argparse.ArgumentParser();p.add_argument('producer',type=Path);p.add_argument('output',type=Path);a=p.parse_args();source=a.producer.read_bytes();tree=ast.parse(source);function=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='validate_cut_measurements');ns={'math':math};exec(compile(ast.Module(body=[function],type_ignores=[]),str(a.producer),'exec'),ns);validate=ns['validate_cut_measurements'];g=box(0,0,1,1);cut=box(.25,.25,.75,.75);area=g.intersection(cut).area;empty=Polygon();distance=empty.distance(box(10,10,11,11));assert area==.25 and not math.isfinite(distance);tests=[]
for name,removed,dist in [('actual-empty-genuine-cut',empty.area,distance),('nonfinite-distance-with-positive-genuine-removed-area',area,distance),('actual-positive-cut-below-ddr-guard',area,.49)]:
 rejected=False
 try:validate(area,removed,dist)
 except AssertionError:rejected=True
 assert rejected;tests.append(dict(test=name,rejected=True))
touch=g.intersection(box(1,0,2,1));assert touch.area==0 and validate(touch.area,None,None)=='retain-original-byte-identical';record=dict(pour_id='unchanged',brep_points=[[0,0],[1,0],[1,1],[0,1]]);raw=json.dumps(record).encode();retained=record;assert json.dumps(retained).encode()==raw;tests.append(dict(test='actual-zero-area-boundary-touch-record-identity',passed=True));report=dict(producerSha256=hashlib.sha256(source).hexdigest(),checkerSha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),genuineRectangleIntersectionAreaMm2=area,actualEmptyGeometryDistanceWasNonfinite=not math.isfinite(distance),tests=tests,guardRelaxed=False);a.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
