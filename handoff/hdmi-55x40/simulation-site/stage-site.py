#!/usr/bin/env python3
"""Verify archived public-site bytes; optionally stage a self-contained static copy.

No networking, simulation, canonical input changes, deployment or publication.
Download symlinks resolve existing sibling evidence rather than duplicate it.
"""
import argparse,hashlib,json,shutil
from pathlib import Path

HERE=Path(__file__).resolve().parent
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--stage',type=Path);a=p.parse_args()
H=lambda b:hashlib.sha256(b).hexdigest()
receipt=json.loads((HERE/'public-site-receipt.json').read_bytes())
data=json.loads((HERE/'data/results.json').read_bytes())
assert H((HERE/'data/results.json').read_bytes())==receipt['data_sha256']=='0c3d8bf1d154f20e800dbe7e839b9d055a90c2d65594d060496a5d412fb33cda'
assert data['board']['nativeSha256']=='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6'
fresh=[r for r in data['runs']if r['evidenceClass']=='fresh'];assert len(fresh)==12 and all(r['status']=='complete'for r in fresh)
bridge=json.loads((HERE.parent/'new-board-simulations/receipts/dashboard-bridge.json').read_bytes());assert fresh==bridge['runs']
for f in receipt['live_asset_checks']:
 raw=(HERE/f['path']).read_bytes();assert len(raw)==f['bytes']and H(raw)==f['sha256'],f['path']
for f in data['downloads']:
 raw=(HERE/f['url']).read_bytes();assert len(raw)==f['bytes']and H(raw)==f['sha256']
assets=[f['path']for f in receipt['live_asset_checks']]+['favicon.svg','data/schema.json']
if a.stage:
 dest=a.stage.resolve();assert not dest.is_relative_to(HERE),'Choose a fresh external stage'
 assert not dest.exists()or(dest.is_dir()and not any(dest.iterdir())),'Stage must be absent or empty'
 dest.mkdir(parents=True,exist_ok=True)
 for name in assets:
  to=dest/name;to.parent.mkdir(parents=True,exist_ok=True);to.write_bytes((HERE/name).read_bytes())
 assert all((dest/name).read_bytes()==(HERE/name).read_bytes()for name in assets)
print(json.dumps({'verified':True,'exactPublishedAssets':len(receipt['live_asset_checks']),'freshCompleted':12,'freshRowsEqualSiblingBridge':True,'downloadHashesVerified':4,'stage':str(a.stage)if a.stage else None,'qaReperformed':False,'networkOrPublicationPerformed':False},indent=2))
