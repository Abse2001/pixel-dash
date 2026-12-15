"""Build or apply a digest-checked engineering checkpoint delta."""
import argparse
from difflib import SequenceMatcher
import gzip
import hashlib
import json
from pathlib import Path


def encode(data):
    return json.dumps(data, separators=(',', ':')).encode()


def read(path):
    with gzip.open(path, 'rb') as stream:
        return stream.read()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def restore(base, delta):
    if sha(base) != delta['baseSha256']:
        raise ValueError('Delta expects a different native baseline')
    records = json.loads(base)
    restored = []
    for operation in delta['operations']:
        if 'copy' in operation:
            start, stop = operation['copy']
            if not 0 <= start < stop <= len(records):
                raise ValueError('Delta copy range is outside the native baseline')
            restored.extend(records[start:stop])
        else:
            restored.extend(operation['records'])
    raw = encode(restored)
    if sha(raw) != delta['candidateSha256']:
        raise ValueError('Replayed candidate differs from the audited layout')
    return raw


def create(base, candidate):
    before = json.loads(base)
    after = json.loads(candidate)
    comparator = SequenceMatcher(
        None, [sha(encode(r)) for r in before], [sha(encode(r)) for r in after],
        autojunk=False,
    )
    operations = []
    for kind, i, j, k, l in comparator.get_opcodes():
        if kind == 'equal':
            operations.append({'copy': [i, j]})
        elif k < l:
            operations.append({'records': after[k:l]})
    delta = {'baseSha256': sha(base), 'candidateSha256': sha(candidate),
             'operations': operations}
    if restore(base, delta) != candidate:
        raise ValueError('Candidate did not replay byte for byte')
    return delta


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('create', 'apply'))
    parser.add_argument('base', type=Path, help='Digest-bound native .json.gz')
    parser.add_argument('input', type=Path, help='Candidate or delta .json.gz')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    base, payload = read(args.base), read(args.input)
    raw = (encode(create(base, payload)) if args.action == 'create'
           else restore(base, json.loads(payload)))
    with args.output.open('xb') as handle:
        with gzip.GzipFile(fileobj=handle, mode='wb', compresslevel=6, mtime=0) as compressed:
            compressed.write(raw)


if __name__ == '__main__':
    main()
