#!/usr/bin/env python3
"""Measure connected positive regions in retained Gerber paste artwork.
No export. Dependency: retained checks/ddr_cam.py, gerbonara and shapely.
Usage: python measure-actual-paste.py CHECKS_DIR GERBER_ZIP OUTPUT_JSON LR_ADAPTER_PY
"""
import hashlib,json,sys
from pathlib import Path
sys.path.insert(0,sys.argv[1]);import ddr_cam
adapter=Path(sys.argv[4]);adapter_prefix=adapter.read_text().split('\ntry:runpy.run_path',1)[0]
assert 'analytic90DegreeSwapTestPassed' not in adapter_prefix
adapter_ns={};exec(compile(adapter_prefix,str(adapter),'exec'),adapter_ns)
archive=Path(sys.argv[2]);rows=[]
for member in('F_Paste.gbr','B_Paste.gbr'):
 g=ddr_cam.artwork(archive,member)
 for n,p in enumerate(g.geoms if g.geom_type=='MultiPolygon'else[g]):
  r=p.minimum_rotated_rectangle;points=list(r.exterior.coords);dims=sorted({round(((a[0]-b[0])**2+(a[1]-b[1])**2)**.5,9)for a,b in zip(points,points[1:])})
  rows.append({'member':member,'region':n,'centerMm':[p.centroid.x,p.centroid.y],'areaMm2':p.area,'perimeterMm':p.length,'minRotatedBoxWidthMm':dims[0],**{f'AR{t}':p.area/p.length/(t/1000)for t in(80,100,120)}})
r={'archiveSha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'camHelperSha256':hashlib.sha256(Path(ddr_cam.__file__).read_bytes()).hexdigest(),'lrAdapterSha256':hashlib.sha256(adapter.read_bytes()).hexdigest(),'lrAdapterAnalyticControlPassed':True,'lrEvents':len(adapter_ns['events']),'regionCount':len(rows),'countsByMember':{m:sum(p['member']==m for p in rows)for m in('F_Paste.gbr','B_Paste.gbr')},'minimumAreaRatioRegion':min(rows,key=lambda p:p['AR80']),'minimumRotatedBoxWidthRegion':min(rows,key=lambda p:p['minRotatedBoxWidthMm']),'belowAR066':{str(t):sum(p[f'AR{t}']<.66 for p in rows)for t in(80,100,120)},'scope':'Actual connected Gerber paste regions with retained fail-closed LR adapter. Curves polygonized by retained helper; AR numeric approximation, not measured manufactured foil or print yield. No geometry edits or export. Region numbers are helper iteration IDs, not stable native IDs.'}
Path(sys.argv[3]).write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
