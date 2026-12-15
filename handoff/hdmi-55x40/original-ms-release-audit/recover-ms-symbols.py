#!/usr/bin/env python3
"""Recover actual MS kernel symbols after an independently mapped holdout. No build."""
import argparse, collections, hashlib, json, os, subprocess, sys, tempfile, zipfile
from pathlib import Path

PIN = {
    'extractor': 'e39db53723ae97f8fa45cae3626224212b382fef1318564b20ac3a7355530097',
    'peewee': '4c5db9d2a3c4ae9a5725b229c29af51dbd063193f3a6c03b837974a90e44548c',
    'holdout_image': 'a21a6681cddfde74902bb38a86f0dd807b318c381e9592419ae839f1313e1b62',
    'holdout_map': 'f9769b33e1a7e2a6d2761dc6571331db6716ae939ade0d8dfe33a7dac0d37567',
    'ms_image': '67285ecd451bff93ba10a36a441ba3733ec44208883115b8dce0ccceac4695df',
}

def sha(data): return hashlib.sha256(data).hexdigest()
def checked(path, key):
    data = path.read_bytes()
    if sha(data) != PIN[key]: raise ValueError('Pinned input mismatch: ' + key)
    return data
def triples(data):
    rows = [tuple(line.split()) for line in data.decode().splitlines()]
    if not rows or any(len(row) != 3 for row in rows): raise ValueError('Invalid symbol rows')
    return rows
def validate_holdout(recovered, actual):
    mismatches = collections.Counter(recovered) - collections.Counter(actual)
    if mismatches: raise ValueError('Recovered holdout differs from actual linker map')
    if len(recovered) != 25983: raise ValueError('Unexpected holdout symbol count')
    if [r for r in recovered if r[2] == 'sdhci_omap_probe'] != [('c0550840', 't', 'sdhci_omap_probe')]:
        raise ValueError('Holdout required symbol mismatch')

def main():
    p = argparse.ArgumentParser(description=__doc__)
    for key in PIN: p.add_argument('--' + key.replace('_', '-'), type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--receipt', type=Path, required=True)
    a = p.parse_args()
    if a.output.exists() or a.receipt.exists(): raise ValueError('Refusing overwrite')
    data = {key: checked(getattr(a, key), key) for key in PIN}
    controls = []
    try:
        if sha(data['holdout_image']) != PIN['ms_image']: raise ValueError('Wrong MS image')
    except ValueError:
        controls.append(dict(control='ADV image substituted for MS', rejected=True))
    else: raise ValueError('Wrong-image negative accepted')
    with tempfile.TemporaryDirectory(prefix='ms-kallsyms-') as td:
        root = Path(td); lib = root/'lib'; lib.mkdir()
        for key in ('extractor', 'peewee'):
            with zipfile.ZipFile(getattr(a, key)) as z:
                for name in z.namelist():
                    path = Path(name)
                    if path.is_absolute() or '..' in path.parts: raise ValueError('Unsafe wheel member')
                z.extractall(lib)
        env = dict(os.environ, PYTHONPATH=str(lib))
        def extract(image, label):
            target = root/label
            run = subprocess.run([sys.executable, '-m', 'vmlinux_to_elf.scripts.kallsyms_finder',
                                  str(image.resolve()), '--output', str(target)],
                                 cwd=root, env=env, capture_output=True)
            if run.returncode: raise RuntimeError('Unmodified extractor failed: ' + run.stderr.decode())
            result = target.with_suffix('.kallsyms').read_bytes()
            return result, triples(result)
        holdout_bytes, holdout = extract(a.holdout_image, 'holdout')
        actual = triples(data['holdout_map']); validate_holdout(holdout, actual)
        try: validate_holdout(holdout, [r for r in actual if r[2] != 'sdhci_omap_probe'])
        except ValueError: controls.append(dict(control='Required symbol removed from actual holdout map', rejected=True))
        else: raise ValueError('Map negative accepted')
        ms_bytes, ms = extract(a.ms_image, 'ms')
        expected = [('c054b4c8', 't', 'sdhci_omap_probe')]
        if len(ms) != 25864 or [r for r in ms if r[2] == 'sdhci_omap_probe'] != expected:
            raise ValueError('Actual MS kernel symbol recovery differs')
        if sha(ms_bytes) != '5f4d2eb14cfc1a8506a1f2679bdcef750d1bc9154d1a4d4c0adbb0e5c2bb39e7':
            raise ValueError('MS recovered-table digest differs')
        a.output.write_bytes(ms_bytes)
        report = dict(scope='Derived embedded kallsyms, not recovered original System.map bytes or a rebuild',
                      inputSha256=PIN, holdoutRecoveredSymbols=len(holdout),
                      holdoutActualLinkerSymbols=len(actual), holdoutMismatchedTriples=0,
                      holdoutRecoveredSha256=sha(holdout_bytes), msRecoveredSymbols=len(ms),
                      msRecoveredSha256=sha(ms_bytes), msLinkedProbe=expected,
                      negativeControls=controls, sourceOrImageChanged=False,
                      hardwareBootTested=False, manufacturingApproval=False)
        a.receipt.write_text(json.dumps(report, indent=2)+'\n')
        print(json.dumps(dict(holdoutExactTriples=len(holdout), msActualSymbols=len(ms), passed=True)))
if __name__ == '__main__': main()
