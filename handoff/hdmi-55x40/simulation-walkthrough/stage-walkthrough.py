"""Verify the current public walkthrough and optionally stage exact static files."""
import argparse,hashlib,json,math,shutil
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--stage',type=Path);a=p.parse_args();root=Path(__file__).resolve().parent;web=root/'web';receipt=json.loads((root/'publication.json').read_text());assets=receipt['live_asset_checks'];H=lambda b:hashlib.sha256(b).hexdigest()
assert receipt['deployment']['status']=='succeeded' and receipt['access']=='public'
for f in assets:
 b=(web/f['path']).read_bytes();assert len(b)==f['bytes'] and H(b)==f['sha256'],f['path']
d=json.loads((web/'data/explorer.json').read_text());frozen=json.loads((root.parent/'new-board-simulations/receipts/new-ms-screen.json').read_text());assert d['nativeSha256']==frozen['nativeSha256'] and d['physicalQualified'] is False and len(d['cases'])==12
assert {(c['lane'],c['corner']) for c in d['cases']}=={(l,c) for l in ['TX0','TX1','TX2','CLK'] for c in ['strong_light','typ','weak_heavy']}
for c in d['cases']:
 original=next(v for v in frozen['rows'] if v['lane']==c['lane'] and v['corner']==c['corner']);assert c['metrics']==original['metricsWithHdmiOnlyXT'] and c['waveformSha256']==original['waveformSha256'];assert len(c['eye']['prbs_mV'])==32 and len(c['eye']['xUI'])==201
 assert all(len(row)==201 and all(math.isfinite(v) for v in row) for row in c['eye']['prbs_mV'])
 if c['lane']=='CLK':assert c['eye']['pattern']=='Alternating clock traffic'
if a.stage:
 dest=a.stage.resolve();assert not dest.is_relative_to(root),'Use a fresh external directory';assert not dest.exists() or not any(dest.iterdir()),'Stage must be absent or empty';dest.mkdir(parents=True,exist_ok=True)
 for f in assets:
  out=dest/f['path'];out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes((web/f['path']).read_bytes());assert H(out.read_bytes())==f['sha256']
print(json.dumps({'verified':True,'publicAssets':len(assets),'originalMetricsUnchanged':12,'eyeSamplesPerTrace':201,'trafficTracesPerCase':32,'clockAlternates':True,'stage':str(a.stage) if a.stage else None,'freshChannelSimulation':False}))
