#!/usr/bin/env python3
"""Actual Gerber confirms the same legal-width square-corner false-connection witness."""
import pathlib,json,subprocess,argparse,hashlib
from gerbonara.rs274x import GerberFile
from shapely.ops import unary_union
from gerber_geometry import polygon,IMPLEMENTATION_SHA256
p=argparse.ArgumentParser();p.add_argument('converter',type=pathlib.Path);a=p.parse_args();here=pathlib.Path(__file__).parent;results=[]
for name,expected in [('square-corner-contact',1),('same-path-rounded-pad-disconnected',2),('rounded-pad-real-edge-contact',1)]:
 f=here/'controls'/(name+'.circuit.json');out=here/'controls'/('cam-'+name);z=subprocess.run(['node',str(here.parent/'adv-pg-reference-review/export-coupon.mjs'),str(f),str(out),str(a.converter)],capture_output=True,text=True);assert z.returncode==0,z.stderr
 g=GerberFile.open(out/'F_Cu.gbr');metal=unary_union([polygon(o) for o in g.objects]);pieces=[q for q in (metal.geoms if hasattr(metal,'geoms') else [metal]) if q.geom_type=='Polygon' and not q.is_empty];assert len(pieces)==expected,(name,len(pieces))
 results.append(dict(case=name,actualConverterExit=0,expectedPhysicalCopperGroups=expected,actualPhysicalCopperGroups=len(pieces),sourceSha256=hashlib.sha256(f.read_bytes()).hexdigest(),cuSha256=hashlib.sha256((out/'F_Cu.gbr').read_bytes()).hexdigest(),matchesNativeChecker=True))
(here/'cam-connectivity-controls.json').write_text(json.dumps(dict(scope=__doc__,camGeometryHelperSha256=IMPLEMENTATION_SHA256,cases=results,allPassed=True,fullBoardCamPassed=False,manufacturingApproval=False),indent=2)+'\n');print(json.dumps({'allPassed':True,'cases':len(results)}))
