"""Independent actualoperator proof for extended localPECreferenceplane, beyond its blade attachment."""
import sys,pathlib,runpy,numpy as np,json,hashlib
p=pathlib.Path(sys.argv[1]);ns=runpy.run_path(str(pathlib.Path(__file__).with_name('read-pec-network-generic.py')));coords=ns['coords'];find=ns['find'];node=ns['node'];x=-21.024972;y=-16.299995;points={}
for name,xyz in {'sourceStar':(x,y,.8),'loadStar':(x,y,.45),'groundPlaneFarPP':(x+.6,y+.6,0),'groundPlaneFarNN':(x-.6,y-.6,0)}.items():
 ids=[int(np.argmin(abs(c-v))) for c,v in zip(coords,xyz)];actual=[float(c[i]) for c,i in zip(coords,ids)];assert max(abs(a-b) for a,b in zip(actual,xyz))<.101;points[name]={'actualMm':actual,'component':find(node(*ids[::-1]))}
passed=len({v['component'] for v in points.values()})==1
r={'operatorSha256':hashlib.sha256((p/'operator_dump.vtr').read_bytes()).hexdigest(),'allStarsAndExtendedReferencePlaneContinuous':passed,'points':points,'scope':'FinitePECplaneAIR reference, not infinity/earth or PCB groundcalibration.','auditorSha256':hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest()};(p/'extended-ground-plane-proof.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2));sys.exit(0 if passed else 1)
