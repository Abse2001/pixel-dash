#!/usr/bin/env python3
"""Reduce a supplied bound actual copper report; do not rerun or qualify the board."""
import argparse,json,hashlib,pathlib
p=argparse.ArgumentParser();p.add_argument('report',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args();raw=a.report.read_bytes();r=json.loads(raw)
assert r['circuitSha256']=='9f4cbaf9c92c8c3ee85f7e16fa26d9869d01c21a3f542b0f31513f80625af1a7'
assert r['padGeometrySha256']=='ab0420bd220a04041d5684c25c743d108a51a6606f5f919f66fe449e71c5257c'
assert (r['netCount'],len(r['disconnectedNets']),len(r['shorts']))==(224,90,157) and not r['pass_']
ref=next(q for q in r['components'] if q['net']=='ADV_REXT');assert len(ref['groups'])==1 and set(ref['groups'][0]['pads'])=={'R_ADV_REXT.1','U_HDMI_ADV.14'}
ground=next(q for q in r['components'] if q['net']=='GND');g=[q for q in ground['groups'] if 'R_ADV_REXT.2' in q['pads']];assert len(g)==1;g=g[0];assert len(g['pads'])==257 and len(g['vias'])==283 and any(q.startswith('U1.') for q in g['pads'])
out=dict(nativeSha256=r['circuitSha256'],reportSha256=hashlib.sha256(raw).hexdigest(),reportHashIsRunProvenanceNotGoldenSerialization=True,checkerSha256=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),padGeometrySha256=r['padGeometrySha256'],inputsSha256=r['inputsSha256'],netCount=224,disconnectedNetCount=90,contactCount=157,referenceGroupPads=sorted(ref['groups'][0]['pads']),groundPadCount=257,groundViaCount=283,groundIncludesCpuPads=True,fullNativeElectricalPassed=False,manufacturingApproval=False)
a.output.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:out[k] for k in ['netCount','disconnectedNetCount','contactCount','groundPadCount','groundViaCount']}))
