#!/usr/bin/env python3
"""Verify actual v11 AVC rail roles; do not relabel or alter source/copper."""
import pathlib,json,gzip,hashlib,argparse
p=pathlib.Path(__file__).parent;a=argparse.ArgumentParser();a.add_argument('native',type=pathlib.Path);args=a.parse_args()
b=args.native.read_bytes();b=gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b
sha=hashlib.sha256(b).hexdigest();assert sha=='8e7deae0f92fe9152d22b1a14088e6738e155ceba486d223dd8f4ff8834b87d3'
n=json.loads(b);sc=next(q for q in n if q['type']=='source_component' and q['name']=='U_VIDEO_ISO')
ports={q['name']:q for q in n if q['type']=='source_port' and q['source_component_id']==sc['source_component_id']}
nets={q['subcircuit_connectivity_map_key']:q['name'] for q in n if q['type']=='source_net' and 'subcircuit_connectivity_map_key' in q}
expected={**{q:'GPIO_IO' for q in ['B4','D4','H4','L4','N4','A1','P1','P2','P3','P4','P5','P6']},**{q:'ADV_DVDD_1V8' for q in ['B3','D3','H3','L3','N3']},**{q:'ADV_VIDEO_OE_N' for q in ['A2','A3','A4','A5','A6']}}
bindings={pin:nets[ports[pin]['subcircuit_connectivity_map_key']] for pin in expected};assert bindings==expected
d=json.loads((p/'avc-source-ledger.json').read_text());assert abs(d['originalMsVdd3v3A']-sum(d['retiredAllocationsA'].values())-d['advHypothesisVdd3v3A'])<1e-12
assert d['preservedSocBankStressA']==.250
assert abs(d['advHypothesisVdd3v3A']+.040-d['ifNativeVccaGPIO40mAIsAddedVdd3v3A'])<1e-12
assert d['ifNativeVccaGPIO40mAIsAddedVdd3v3A']>d['pmicLdo4RatedA']
assert d['rawVccaAlternative']['vdd3v3WithOpenDrainBufferAllowanceA']<d['pmicLdo4RatedA']
r=dict(nativeSha256=sha,actualBindings=bindings,ledgerArithmeticChecked=True,sourceBudgetMismatchConfirmed=True,rawAlternativeAdopted=False,commonNativePass=False,physicalPass=False,manufacturingReady=False)
(p/'avc-source-binding-replay.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
