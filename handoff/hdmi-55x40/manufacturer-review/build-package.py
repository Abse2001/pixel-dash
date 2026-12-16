#!/usr/bin/env python3
"""Deterministic factory-review packet; verifies frozen evidence, never sends/orders."""
import argparse
import collections
import csv
import hashlib
import io
import json
from pathlib import Path
import zipfile

HERE = Path(__file__).resolve().parent
HAND = HERE.parent
H = lambda b: hashlib.sha256(b).hexdigest()
NATIVE = '4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6'
GERBER_MEMBERS = set('In2_Cu.gbr F_SilkScreen.gbr drill_npth.drl In3_Cu.gbr B_Fab.gbr F_Fab.gbr In4_Cu.gbr B_SilkScreen.gbr In1_Cu.gbr drill-L1-L6.drl B_Paste.gbr Edge_Cuts.gbr B_Cu.gbr F_Mask.gbr F_Paste.gbr F_Cu.gbr B_Mask.gbr'.split())
p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--verify-only', action='store_true')
args = p.parse_args()

def dump(v):
    return (json.dumps(v, indent=2, sort_keys=True) + '\n').encode()

def safe_name(n):
    assert not Path(n).is_absolute() and '..' not in Path(n).parts, n
    return n

payload = {}
worker_counts = {}
for stream, manifest_name in [('placement', 'manifest.json'), ('process', 'SHA256-MANIFEST.json'), ('procurement', 'SHA256-MANIFEST.json')]:
    root = HERE / 'evidence' / stream
    m = json.loads((root / manifest_name).read_bytes())
    entries = m['files'] if 'files' in m else [dict(file=k, sha256=v['sha256'] if isinstance(v, dict) else v, bytes=v.get('bytes') if isinstance(v, dict) else None) for k, v in m.items()]
    for e in entries:
        n = safe_name(e['file']); data = (root / n).read_bytes()
        assert H(data) == e['sha256'], (stream, n)
        assert e.get('bytes') is None or len(data) == e['bytes'], (stream, n)
        payload['evidence/' + stream + '/' + n] = data
    payload['evidence/' + stream + '/' + manifest_name] = (root / manifest_name).read_bytes()
    worker_counts[stream] = len(entries)

idx = json.loads((HAND / 'original-ms-order-packet/file-index.json').read_bytes())
assert idx['nativeSha256'] == NATIVE
names = ['01-FAB/module-gerbers-4f2e.zip', '02-ASSEMBLY/BOM-EXACT-PER-REF.csv', '02-ASSEMBLY/CPL-NATIVE-FOR-REVIEW.csv', '02-ASSEMBLY/manufacturer-top-reference.csv', '02-ASSEMBLY/assembly-overlay-receipt.json']
assert len(idx['files']) == len(names) == 5
for e, n in zip(idx['files'], names):
    data = (HAND / safe_name(e['relativeToHandoff'])).read_bytes()
    assert H(data) == e['sha256'] and len(data) == e['bytes'], n
    payload[n] = data
contract = (HAND.parents[1] / 'source/pipeline/module/native-package-envelope-contracts.json').read_bytes()
assert H(contract) == '581bb13914104e85abd3405962a9c5b3b9699bace5f9b56b3503329eef140914'
payload['02-ASSEMBLY/native-package-envelope-contracts.json'] = contract
with zipfile.ZipFile(io.BytesIO(payload[names[0]])) as z:
    assert set(z.namelist()) == GERBER_MEMBERS and len(z.namelist()) == 17
    assert z.testzip() is None

bom = list(csv.DictReader(io.StringIO(payload[names[1]].decode())))
cpl = list(csv.DictReader(io.StringIO(payload[names[2]].decode())))
assert len(bom) == len(cpl) == 265
assert len({r['Designator'] for r in bom}) == len({r['Designator'] for r in cpl}) == 265
assert {r['Designator'] for r in bom} == {r['Designator'] for r in cpl}
groups = collections.defaultdict(list)
for r in bom:
    groups[r['Manufacturer Part'], r['LCSC Part #']].append(r['Designator'])
assert len(groups) == 53
buf = io.StringIO(newline='')
w = csv.DictWriter(buf, fieldnames=['Designator', 'Manufacturer Part', 'LCSC Part #', 'Quantity Per Board', 'Package Identity For Review', 'Package Source'])
w.writeheader()
for (mpn, code), refs in sorted(groups.items()):
    prod = json.loads((HAND / 'ms-populated-supplier-identity' / (code + '-product.json')).read_bytes())
    assert prod['mpn'] == mpn and prod['sku'] == code, (mpn, code, prod['mpn'])
    pkgs = [e['value'] for e in prod['additionalProperty'] if e['name'].lower() == 'package']
    assert len(pkgs) == 1, (mpn, pkgs)
    package, source = pkgs[0], 'Retained distributor identity; not current stock or factory footprint zero'
    if mpn == 'DMN2053UW-7':
        package, source = 'SOT-323', 'Diodes datasheet ordering table; overrides conflicting distributor attributes'
    elif mpn == 'TPS3808G01DBVR':
        package, source = 'DBV6 / SOT-23-6', 'TI selected-part/package identity'
    w.writerow({'Designator': ','.join(sorted(refs)), 'Manufacturer Part': mpn, 'LCSC Part #': code, 'Quantity Per Board': len(refs), 'Package Identity For Review': package, 'Package Source': source})
grouped = buf.getvalue().encode()
grouped_path = HERE / 'BOM-GROUPED-FOR-REVIEW.csv'
if args.verify_only:
    assert grouped_path.read_bytes() == grouped
else:
    grouped_path.write_bytes(grouped)
payload['02-ASSEMBLY/BOM-GROUPED-FOR-REVIEW.csv'] = grouped
for name in ['README.md', 'FACTORY-REVIEW-REQUEST.md', 'build-package.py']:
    payload[name] = (HERE / name).read_bytes()
manifest = dict(scope='Technical review only; no manufacture, assembly, order, purchase, substitution or upload authorized.', nativeSha256=NATIVE, sourceCommit='b4b5aab7eb431c9e430b500a57384881aac453b2', files={n: dict(bytes=len(b), sha256=H(b)) for n,b in sorted(payload.items())})
payload['SHA256-MANIFEST.json'] = dump(manifest)
archive = HERE / 'factory-review-only.zip'
if not args.verify_only:
    with zipfile.ZipFile(archive, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for n,b in sorted(payload.items()):
            zi = zipfile.ZipInfo(n, date_time=(2026,12,16,0,0,0))
            zi.compress_type = zipfile.ZIP_DEFLATED; zi.external_attr = 0o100644 << 16
            z.writestr(zi, b, compresslevel=9)
with zipfile.ZipFile(archive) as z:
    assert len(z.namelist()) == len(payload) and set(z.namelist()) == set(payload)
    assert z.testzip() is None
    for n,b in payload.items():
        assert z.read(n) == b, n
    assert json.loads(z.read('SHA256-MANIFEST.json')) == manifest
assert archive.stat().st_size < 10_000_000
receipt = dict(passed=True, nativeSha256=NATIVE, archiveSha256=H(archive.read_bytes()), archiveBytes=archive.stat().st_size, archiveMembers=len(payload), exactCanonicalFilesVerified=5, additionalEnvelopeContractHashVerified=True, innerGerberMembers=17, workerManifestFilesVerified=worker_counts, populatedReferences=265, groupedMpnSupplierPairs=53, allArchiveMembersReadBackEqual=True, belowTenMillionBytes=True, canonicalChanges=False, networkContact=False, order=False, manufacturingApproval=False)
if args.verify_only:
    assert json.loads((HERE / 'package-receipt.json').read_bytes()) == receipt
else:
    (HERE / 'package-receipt.json').write_bytes(dump(receipt))
print(json.dumps(receipt, indent=2))
