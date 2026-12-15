#!/usr/bin/env python3
"""Inventory evidence completeness; never grant electrical or manufacturing approval."""
import argparse, hashlib, json, pathlib
p = argparse.ArgumentParser(description=__doc__)
p.add_argument('record', type=pathlib.Path)
a = p.parse_args()
d = json.loads(a.record.read_text())
missing = []
for field in ('boardNativeSha256', 'assemblyVariant', 'boardSerial', 'receiverGuaranteedLimitsSource'):
    if not d.get(field): missing.append(field)
for field, value in d.get('receiverLimits', {}).items():
    if value is None: missing.append('receiverLimits.' + field)
for field, value in d.get('coverage', {}).items():
    if value is not True: missing.append('coverage.' + field)
for collection, fields in [('captureRecords', 'requiredCaptureFields'), ('thermalRecords', 'requiredThermalFields')]:
    records = d.get(collection, [])
    if not records: missing.append(collection)
    for i, record in enumerate(records):
        for field in d[fields]:
            if record.get(field) is None or record.get(field) == '': missing.append(f'{collection}[{i}].{field}')
        if record.get('file'):
            path = a.record.parent / record['file']
            if not path.is_file(): missing.append(f'{collection}[{i}].file unavailable')
            elif hashlib.sha256(path.read_bytes()).hexdigest() != record.get('sha256'):
                missing.append(f'{collection}[{i}].sha256 mismatch')
print(json.dumps(dict(evidenceComplete=not missing, missing=missing,
                     manufacturingApproval=False,
                     scope='Completeness and file integrity only. Engineering review must assess recorded limits, uncertainty and corner coverage.'), indent=2))
raise SystemExit(1 if missing else 0)
