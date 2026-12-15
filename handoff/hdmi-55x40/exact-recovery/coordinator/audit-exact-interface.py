#!/usr/bin/env python3
"""Bind exact HDMI native bytes and check the unchanged mechanical/interface projection.
This is not a connectivity, clearance, CAM or electrical qualification.
"""
import argparse, gzip, hashlib, json
from pathlib import Path
EXPECTED_BASE='7a6b0ad2826a9003a0c292847b4cc77396616909fc3547a544e917f00fbb568b'
EXPECTED_NATIVE='957df71c175f9c67d2dd97b512df4e80b8bfc953c6a9f40359ce383131d4fbd8'
def load(path):
    raw=path.read_bytes()
    if path.suffix=='.gz': raw=gzip.decompress(raw)
    return raw,json.loads(raw)
def sha(raw): return hashlib.sha256(raw).hexdigest()
def canonical(value): return json.dumps(value,sort_keys=True,separators=(',',':')).encode()
def projection(circuit):
    source={r['source_component_id'] for r in circuit if r['type']=='source_component' and r['name'] in ('J1','J2')}
    component={r['pcb_component_id'] for r in circuit if r['type']=='pcb_component' and r.get('source_component_id') in source}
    return [r for r in circuit if r['type'] not in ('pcb_solder_paste','cad_component') and
            (r['type'] in ('pcb_board','pcb_hole') or r.get('source_component_id') in source or r.get('pcb_component_id') in component)]
def audit(base,native):
    a,b=projection(base),projection(native)
    board=[r for r in native if r['type']=='pcb_board']
    holes=[r for r in native if r['type']=='pcb_hole']
    vias=[r for r in native if r['type']=='pcb_via']
    frozen_types=('source_component','source_port','source_trace','pcb_component','pcb_smtpad','pcb_port','pcb_solder_paste','pcb_courtyard_outline')
    frozen={t:dict(records=sum(r['type']==t for r in native),unchanged=canonical([r for r in base if r['type']==t])==canonical([r for r in native if r['type']==t])) for t in frozen_types}
    checks=dict(authoredConnectivityAndFootprintsUnchanged=all(v['unchanged'] for v in frozen.values()),mechanicalInterfaceRecords=len(b)==631 and canonical(a)==canonical(b),
      boardOutline=len(board)==1 and board[0]['width']==55 and board[0]['height']==40 and board[0]['thickness']==1 and board[0]['num_layers']==6,
      mountingBores=len(holes)==4 and all(r['hole_diameter']==2.7 for r in holes),
      actualViaDimensions=len(vias)==1027 and all(r['hole_diameter']>=.15 and r['outer_diameter']>=.25 for r in vias))
    return dict(scope=__doc__.strip(),checks=checks,passed=all(checks.values()),mechanicalInterfaceRecords=len(b),
      frozenRecordTypes=frozen,projectionSha256=sha(canonical(b)),platedVias=len(vias),minimumActualViaDrillMm=min(r['hole_diameter'] for r in vias),
      minimumActualViaLandMm=min(r['outer_diameter'] for r in vias),
      legacyBoardMetadataMinimumViaDrillMm=board[0].get('min_via_hole_diameter'),
      manufacturingApproval=False)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('baseline',type=Path); p.add_argument('native',type=Path)
    a=p.parse_args(); br,b=load(a.baseline); nr,n=load(a.native)
    if sha(br)!=EXPECTED_BASE or sha(nr)!=EXPECTED_NATIVE: raise SystemExit('BLOCKED: input native SHA-256 mismatch')
    r=audit(b,n);r.update(baselineSha256=sha(br),nativeSha256=sha(nr),nativeBytes=len(nr),nativeRecords=len(n))
    print(json.dumps(r,indent=2));raise SystemExit(0 if r['passed'] else 1)
if __name__=='__main__': main()
