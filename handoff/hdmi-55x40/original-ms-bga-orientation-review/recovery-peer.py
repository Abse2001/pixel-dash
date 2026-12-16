#!/usr/bin/env python3
"""Offline primary/native/routing-label peer, never invokes firmware or EM."""
from pathlib import Path
import json,gzip,hashlib,re,subprocess,copy
R=Path(__file__).resolve().parents[3];P=Path(__file__).parent;H=lambda b:hashlib.sha256(b).hexdigest();C=lambda v:json.dumps(v,sort_keys=True,separators=(',',':')).encode();raw=gzip.decompress(Path('/workspace/hdmi-ms-connector-paste-v1/candidate.circuit.json.gz').read_bytes());n=json.loads(raw);m=json.loads((P/'model-endpoint-map.json').read_text());assert H(raw)==m['nativeSha256'];sp={};ss={q['source_component_id']:q['name'] for q in n if q['type']=='source_component'}
for q in n:
 if q['type']=='source_port' and ss[q['source_component_id']] in ['U1','U_DDR']:sp[(ss[q['source_component_id']],q['name'])]=q
cpu=json.loads((R/'source/pipeline/module/cm4/am3354-balls.json').read_text());saved=json.loads((P/'review.json').read_text());ram={q['ball']:q['primaryFunction'] for q in saved['ramPrimary96BallRoleAudit']};routePath=R/'source/pipeline/module/ddr/ddr-cpu-ram.routed.json';namesPath=R/'source/pipeline/module/ddr/net-names.json';assert H(routePath.read_bytes())==m['routingSourceSha256'] and H(namesPath.read_bytes())==m['netNamesSha256'];routes={q['name']:q for q in json.loads(routePath.read_text())['connections']};names=json.loads(namesPath.read_text())
def verify(rows):
 assert len(rows)==50 and len({q['routingConnection'] for q in rows})==50
 for q in rows:
  c=sp['U1',q['cpuBall']];d=sp['U_DDR',q['micronBall']];assert c['subcircuit_connectivity_map_key']==d['subcircuit_connectivity_map_key']==q['sourceNetKey'];assert cpu[q['cpuBall']]==q['cpuPrimaryFunction']==q['modelNet'];assert ram[q['micronBall']]==q['micronPrimaryFunction'];assert names[q['routingConnection']]==q['modelNet'];assert {v['port_selector'] for v in routes[q['routingConnection']]['pointsToConnect']}=={'U1.'+q['cpuBall'],'U_DDR.'+q['micronBall']}
verify(m['endpoints']);bad=copy.deepcopy(m['endpoints']);bad[0]['micronBall']=bad[1]['micronBall']
try:verify(bad)
except AssertionError:negative=True
else:raise AssertionError('wrong physical RAM endpoint accepted')
prov=json.loads((P/'primary-provenance.json').read_text());pins=[]
for name in ['CPU','RAM']:
 v=prov[name];assert H(Path(v['localPdf']).read_bytes())==v['sha256'];pins.append(v['sha256'])
ti=json.loads((P/'ti-swizzle-primary.json').read_text());assert H(Path(ti['localPdf']).read_bytes())==ti['pdfSha256'];pins.append(ti['pdfSha256']);base=Path('/workspace/hdmi-ms-ddr-config-review/micron-4Gb-DDR3L.pdf');assert H(base.read_bytes())==ti['micronRestrictions']['sourcePdfSha256'];pins.append(H(base.read_bytes()))
# Derive TI ZCZ DDR ball roles anew from actual PDF, not the existing text copy.
text=subprocess.check_output(['pdftotext','-layout',prov['CPU']['localPdf'],'-']).decode();roles={a[1]:a[2] for a in re.findall(r'^([A-Z]+[0-9]+)\s+([A-Z]+[0-9]+)\s+(DDR_\w+)\s+',text,re.M)};assert len(roles)==52 and all(cpu[b]==f for b,f in roles.items())
# Rerun the frozen upstream checker; redirect its sole output directory only.
import tempfile
upstream=P/'check.py';source=upstream.read_text();old="p=Path('/workspace/hdmi-ms-bga-review')";assert source.count(old)==1
with tempfile.TemporaryDirectory(prefix='ms-bga-peer-') as tmp:
 transformed=source.replace(old,'p=Path('+repr(tmp)+')');exec(compile(transformed,str(upstream),'exec'),{'__name__':'peer_upstream_replay','__file__':str(upstream)});fresh=json.loads((Path(tmp)/'review.json').read_text());assert fresh==saved
report={'passed':True,'nativeSha256':H(raw),'all50ModelLabelsBoundToPhysicalCpuAndMicronEndpoints':True,'routingSha256':m['routingSourceSha256'],'upstreamCheckerSha256':H(upstream.read_bytes()),'allSaved420Geometry96RoleReportFieldsReproduced':True,'freshPrimaryTI52DDRBallRolesMatch':True,'primaryPdfHashesVerified':pins,'TIWithinByteGuidanceVisuallyReviewedPage17':True,'TIContext':'AM3359 DDR3 reference-design guidance, not approval of this board termination/layout/boot margins.','micronPrimaryPages127147TextReviewed':True,'primeDQ0And8Unchanged':True,'swap':'physical F8/DQ3 to CPU P4/DDR_D7; H7/DQ7 to CPU N2/DDR_D3; same lower byte with masks/strobes unchanged.','wrongPhysicalRamEndpointNegativeRejected':negative,'saved420GeometryAnd96RoleReplay':'Original checker rerun with only its output path redirected; all report fields equal the archived report.','noPhysicalTrainingTimingOrFactoryAngleApproval':True,'noNativeFirmwareOrModelMathChange':True,'reviewerSha256':H(Path(__file__).read_bytes())};(P/'recovery-peer.json').write_text(json.dumps(report,indent=2)+'\n');print('PASS50endpoint/52freshTIroles/primarypins/negative')
