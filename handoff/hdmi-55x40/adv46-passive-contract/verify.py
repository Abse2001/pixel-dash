#!/usr/bin/env python3
"""Independent pin/MPN/land contract checks plus guarded transient source output."""
import argparse,copy,gzip,hashlib,json,math
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
C=lambda q:json.dumps(q,sort_keys=True,separators=(',',':')).encode()
def verify(contract,rows):
    sc={q['name']:q for q in rows if q['type']=='source_component'}
    sp={q['source_port_id']:q for q in rows if q['type']=='source_port'}
    pp={q['source_port_id']:q for q in rows if q['type']=='pcb_port'}
    assert len(contract['parts'])==46 and len(contract['sourceOnlyOperations'])==26
    for part in contract['parts']:
        ref=part['ref'];src=sc[ref];assert H(C(src))==part['currentSourceSha256']
        assert len(part['pins'])==2 and part['placement'] is None
        for p in part['pins']:
            actual=sp[p['sourcePortId']]
            assert H(C(actual))==p['sourcePortSha256'] and actual['source_component_id']==src['source_component_id']
            assert actual['pin_number']==p['pin'] and actual['subcircuit_connectivity_map_key']==p['netKey']
        anchors=part['physicalAnchors']
        if ref.startswith('C_ADV_PIN'):
            assert len(anchors)==1 and anchors[0]['pin']==ref[9:] and anchors[0]['ref']=='U_HDMI_ADV'
        if ref.startswith('C_ISO_'):
            assert len(anchors)==1 and anchors[0]['ref']=='U_VIDEO_ISO'
            # Explicit independent table: A=VCCA; B=VCCB. Keep nonuniform K omission.
            expected={'A0':'B4','A1':'D4','A2':'H4','A3':'L4','A4':'N4',
                      'B0':'B3','B1':'D3','B2':'H3','B3':'L3','B4':'N3'}
            assert anchors[0]['pin']==expected[ref[6:]]
        for a in anchors:
            s=sp[a['sourcePortId']];p=pp[a['sourcePortId']]
            assert s['name']==a['pin'] and s['source_component_id']==sc[a['ref']]['source_component_id']
            assert H(C(s))==a['sourcePortSha256'] and H(C(p))==a['pcbPortSha256']
            assert [p['x'],p['y']]==a['centerMm'] and p['layers']==a['layers']
        land=part['landTemplate'];centers=[land['pin1'],land['pin2']];w,h=land['padDimensionsMm']
        if part['kind']=='resistor':assert centers==[[-.475,0],[.475,0]] and [w,h]==[.55,.6]
        else:assert centers==[[-.465,0],[.465,0]] and [w,h]==[.53,.55]
        assert math.isclose(centers[1][0]-centers[0][0]-w,.4,abs_tol=1e-12)
        assert land['bottomTransform']=='mirror X then proper rotation'
    updated=copy.deepcopy(rows);byid={q['source_component_id']:q for q in updated if q['type']=='source_component'}
    for op in contract['sourceOnlyOperations']:
        q=byid[op['sourceComponentId']];assert q==op['before'] and H(C(q))==op['beforeSha256']
        after=op['after'];assert set(after)==set(q)|{'manufacturer_part_number'}
        assert {k:v for k,v in after.items()if k!='manufacturer_part_number'}==q
        assert H(C(after))==op['afterSha256'];q.update(after)
    changed=[(q,z) for q,z in zip(rows,updated)if q!=z]
    assert len(changed)==26 and all(q['type']=='source_component'for q,z in changed)
    return updated

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('native',type=Path);p.add_argument('contract',type=Path);p.add_argument('sourceOutput',type=Path);p.add_argument('report',type=Path);a=p.parse_args()
    raw=gzip.decompress(a.native.read_bytes());assert H(raw)=='e5fd693bcc4eb25474ea7d4dbd9e39af6e8c3f913732e18fb2d83b7d62ab25ce'
    rows=json.loads(raw);c=json.loads(a.contract.read_bytes());updated=verify(c,rows)
    controls=[]
    mutations=[('pin51_wrong_same_net_anchor',lambda x:x['parts'][next(i for i,p in enumerate(x['parts'])if p['ref']=='C_ADV_PIN51')]['physicalAnchors'][0].update(pin='11')),
       ('iso_A_B_supply_swap',lambda x:x['parts'][next(i for i,p in enumerate(x['parts'])if p['ref']=='C_ISO_A0')]['physicalAnchors'][0].update(pin='B3')),
       ('0402_wrong_metric_lands',lambda x:x['parts'][0]['landTemplate'].update(padDimensionsMm=[.79,1.])),
       ('wrong_bottom_transform',lambda x:x['parts'][0]['landTemplate'].update(bottomTransform='rotate then mirror X')),
       ('unreviewed_source_port_change',lambda x:x['parts'][0]['pins'][0].update(netKey='GND')),
       ('source_value_change',lambda x:x['sourceOnlyOperations'][0]['after'].update(resistance=47.))]
    for label,fn in mutations:
        mutated=copy.deepcopy(c);fn(mutated)
        try:verify(mutated,rows)
        except (AssertionError,KeyError):controls.append(dict(control=label,rejected=True))
        else:raise AssertionError('Negative accepted: '+label)
    # Source-only transient input for both actual schema implementations.
    source=[q for q in updated if q['type'].startswith('source_')]
    a.sourceOutput.write_text(json.dumps(source,separators=(',',':'))+'\n')
    report=dict(producerSha256=H(Path(__file__).read_bytes()),nativeSha256=H(raw),contractSha256=H(a.contract.read_bytes()),
        parts=46,physicalAnchors=50,mpnOnlySourceChanges=26,allOtherRecordsByteSemanticEqual=True,
        sourceOutputSha256=H(a.sourceOutput.read_bytes()),sourceRecords=len(source),negativeControls=controls,
        nativeOrPlacementOutput=False,manufacturingHold=True)
    a.report.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
