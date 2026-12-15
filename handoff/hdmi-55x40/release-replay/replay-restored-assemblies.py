#!/usr/bin/env python3
"""Reproduce archived fitted assemblies from the exact restored native checkpoint."""
import argparse, gzip, hashlib, json, pathlib, runpy, sys

if not __debug__:
    raise SystemExit('Python assertions must remain enabled')
p = argparse.ArgumentParser(description=__doc__)
p.add_argument('native', type=pathlib.Path)
p.add_argument('output', type=pathlib.Path)
a = p.parse_args()
repo = pathlib.Path(__file__).resolve().parents[3]
generator = repo / 'source/pipeline/module/hdmi/prepare-pclk-assembly.py'
expected_native = '957df71c175f9c67d2dd97b512df4e80b8bfc953c6a9f40359ce383131d4fbd8'
expected = {'1.8': '850e9f8cc33b0cdf3b561b5e075b5fe397d9cb824be2870e47b9d67b235aee33',
            '3.3': '5f0dbdccd268ae7019fff969cc395c500adc8f9d9bc7bdc8e57471a0b83cc53e'}
raw = gzip.decompress(a.native.read_bytes())
assert hashlib.sha256(raw).hexdigest() == expected_native, 'Exact restored native digest required'
native = json.loads(raw); del raw
def clock(board):
    return [r for r in board if r['type'] == 'pcb_trace' and r.get('net_name') == 'LCD_PCLK_HDMI']
original_clock = clock(native)
assert len(original_clock) == 3
m = runpy.run_path(str(generator))
# Scoped override: the original generator only lists earlier checked predecessors.
# A new input is accepted solely when both output digests reproduce archived records.
m['REVIEWED_LAYOUTS'].add(expected_native)
a.output.mkdir(parents=True, exist_ok=True)
receipt = dict(nativeSha256=expected_native, generatorSha256=hashlib.sha256(generator.read_bytes()).hexdigest(),
               originalNativeRecords=len(native), manufacturingHold=True, physicalEvidencePassed=False,
               scope='Exact deterministic assembly replay and declared metadata; not native connectivity, DC, transient or physical qualification.', variants={})
for voltage, digest in expected.items():
    output = a.output / ('fitted-' + voltage + '.json.gz')
    sys.argv = [str(generator), str(a.native), str(output), '--voltage', voltage]
    m['main']()
    data = gzip.decompress(output.read_bytes())
    assert hashlib.sha256(data).hexdigest() == digest, 'Archived fitted output digest mismatch'
    board = json.loads(data); del data
    original_ids = {r['pcb_trace_id'] for r in original_clock}
    assert [r for r in clock(board) if r['pcb_trace_id'] in original_ids] == original_clock, 'Downstream pixel clock changed'
    parts = {r['name']:r for r in board if r['type'] == 'source_component'}
    receiver = parts['U_HDMI']['source_component_id']
    pin51 = next(r for r in board if r['type'] == 'source_port' and r.get('source_component_id') == receiver and r.get('pin_number') == 51)
    assert pin51['name'] == 'PCLK'
    assert parts['U_GPIO_1V8']['manufacturer_part_number'] == 'TLV75518PDRVR'
    receipt['variants'][voltage] = dict(assemblySha256=digest, matchesArchivedExpected=True,
        records=len(board), downstreamPclkTraceRecordsPreserved=len(original_clock),
        pin51=pin51, receiverMpn=parts['U_HDMI']['manufacturer_part_number'],
        fitted1V8Regulator=parts['U_GPIO_1V8']['manufacturer_part_number'],
        recipeOhm={name:parts[name]['resistance'] for name in ('R_LCD_PCLK_SRC','R_PCLK_TERM_UP','R_PCLK_TERM_DN')},
        externalClamp=parts['D_PCLK_CLAMP']['manufacturer_part_number'],
        capacitorsF={name:parts[name]['capacitance'] for name in ('C_LCD_RC9','C_LCD_RC11','C_SYSBOOT13_DAMP')})
(a.output / 'restored-assembly-binding.json').write_text(json.dumps(receipt, indent=2) + '\n')
