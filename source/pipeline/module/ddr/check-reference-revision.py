"""Check that the approved DDR source and protected native deltas match their recorded evidence."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path

DDR = Path(__file__).resolve().parent
ROUTE_FILE = 'source/pipeline/module/ddr/ddr-cpu-ram.routed.json'
LEDGER_FILE = 'source/pipeline/module/ddr/reference-revision.json'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def record_sha(record):
    canonical = json.dumps(record, sort_keys=True, separators=(',', ':'))
    return sha(canonical.encode())


def check(records=None):
    ledger_bytes = (DDR / 'reference-revision.json').read_bytes()
    ledger = json.loads(ledger_bytes)
    manifest = json.loads((DDR / 'frozen-layout.json').read_text())
    route_sha = sha((DDR / 'ddr-cpu-ram.routed.json').read_bytes())
    if route_sha != ledger['routeAfter'] or route_sha != manifest['files'][ROUTE_FILE]:
        raise ValueError('DDR routed source hash differs from the revised reference')
    if sha(ledger_bytes) != manifest['files'][LEDGER_FILE]:
        raise ValueError('DDR native-delta ledger differs from the revised reference')
    if records is None:
        return

    expected = {(row['type'], row['id']): row['post'] for row in ledger['nativeChanges']}
    found = {}
    for row in records:
        record_type = row['type']
        key = record_type, row.get(f'{record_type}_id')
        if key in expected:
            if key in found:
                raise ValueError(f'Duplicate approved native record {key}')
            found[key] = record_sha(row)
    mismatches = [key for key, digest in expected.items() if found.get(key) != digest]
    if mismatches:
        raise ValueError(f'Native DDR revision has missing or changed approved records: {mismatches}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--candidate', type=Path, help='Optional native .json or .json.gz to check against the approved record hashes')
    args = parser.parse_args()
    records = None
    if args.candidate:
        read = gzip.open if args.candidate.suffix == '.gz' else open
        with read(args.candidate, 'rt', encoding='utf-8') as stream:
            records = json.load(stream)
    check(records)
    print('PASS DDR revision source and native delta hashes' if records is not None else 'PASS DDR revision source and ledger hashes')


if __name__ == '__main__':
    main()
