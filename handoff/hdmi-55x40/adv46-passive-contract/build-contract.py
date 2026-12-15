#!/usr/bin/env python3
"""Bind 46 unplaced passives to actual held62 source ports and reviewed lands.

Produces guarded source-only MPN operations and coordinate-free footprint
templates. It does not place parts or edit a native board.
"""
import argparse, collections, gzip, hashlib, json, math
from pathlib import Path

H=lambda b:hashlib.sha256(b).hexdigest()
canonical=lambda q:json.dumps(q,sort_keys=True,separators=(',',':')).encode()
def build(native,catalog):
    assert H(native)=='e5fd693bcc4eb25474ea7d4dbd9e39af6e8c3f913732e18fb2d83b7d62ab25ce', 'Unreviewed native'
    assert H(catalog)=='da4dda43ab257509986fb2306c6049eeae953b53e5031d86f3dcacd5b87d2951', 'Unreviewed catalogue'
    rows=json.loads(native);cat=json.loads(catalog)
    assert cat['sourceReviewSha256']=='be3f47c3ca267eb7caefc5cc70bc564bff9635b8310b68a77fab0a79ae7aa5f3'
    sc={q['source_component_id']:q for q in rows if q['type']=='source_component'}
    byname={q['name']:q for q in sc.values()}
    ports=collections.defaultdict(list)
    for q in rows:
        if q['type']=='source_port':ports[q['source_component_id']].append(q)
    pp={q['source_port_id']:q for q in rows if q['type']=='pcb_port'}
    placed={q['source_component_id'] for q in rows if q['type']=='pcb_component'}
    selections={q['ref']:q for q in cat['selections']}
    nets={q['subcircuit_connectivity_map_key']:q['name'] for q in rows if q['type']=='source_net' and q.get('subcircuit_connectivity_map_key')}
    names=(['R_ADV_PCLK','R_ADV_SDA','R_ADV_SCL','R_ADV_DDCSDA','R_ADV_DDCSCL','R_ADV_HPD','R_VIDEO_OE']+
           ['R_ISO_OFF_'+str(i) for i in range(20)]+
           ['C_ADV_PIN'+str(i) for i in [1,11,31,51,12,13,15,19,25]]+
           ['C_ISO_'+side+str(i) for side in ['A','B'] for i in range(5)])
    assert len(names)==len(set(names))==46
    result=[];ops=[]
    for name in names:
        src=byname[name];sid=src['source_component_id'];ps=sorted(ports[sid],key=lambda q:q['pin_number'])
        assert sid not in placed and len(ps)==2 and [q['pin_number']for q in ps]==[1,2]
        sel=selections[name];kind=sel['kind'];field={'resistor':'resistance','capacitor':'capacitance'}[kind]
        assert math.isclose(src[field],sel['nominalSI'],rel_tol=1e-12,abs_tol=0)
        assert src.get('manufacturer_part_number',sel['mpn'])==sel['mpn']
        package=cat['packages'][sel['packageId']]
        assert sel['packageId'] in ['R0402_VISHAY_IPC','C0402_SAMSUNG1005']
        # Anchors identify physical pins, never a shared power-net centroid.
        explicit=[]
        if name.startswith('C_ADV_PIN'):explicit=[('U_HDMI_ADV',name.removeprefix('C_ADV_PIN'))]
        elif name.startswith('C_ISO_'):
            side=name[6];i=int(name[7:]);explicit=[('U_VIDEO_ISO',['B','D','H','L','N'][i]+('4'if side=='A'else '3'))]
        elif name=='R_VIDEO_OE':explicit=[('U_VIDEO_ISO','A'+str(i)) for i in range(2,7)]
        else:
            # Signal terminal: pull-up's pin2; pulldown/series source pin1.
            signal=ps[1] if name in ['R_ADV_SDA','R_ADV_SCL','R_ADV_DDCSDA','R_ADV_DDCSCL'] else ps[0]
            target='U_VIDEO_ISO' if name in ['R_ADV_PCLK','R_ISO_OFF_19'] else 'U_HDMI_ADV'
            peers=[q for q in ports[byname[target]['source_component_id']] if q.get('subcircuit_connectivity_map_key')==signal['subcircuit_connectivity_map_key']]
            assert peers, (name,target,'No physical signal anchor')
            explicit=[(target,q['name'])for q in peers]
        anchors=[]
        for owner,pin in explicit:
            p=next(q for q in ports[byname[owner]['source_component_id']] if q['name']==pin)
            assert p['subcircuit_connectivity_map_key'] in {q['subcircuit_connectivity_map_key']for q in ps},(name,owner,pin,'wrong net')
            physical=pp[p['source_port_id']]
            anchors.append(dict(ref=owner,pin=pin,sourcePortId=p['source_port_id'],sourcePortSha256=H(canonical(p)),pcbPortSha256=H(canonical(physical)),centerMm=[physical['x'],physical['y']],layers=physical['layers'],net=nets[p['subcircuit_connectivity_map_key']]))
        proposed=dict(src,manufacturer_part_number=sel['mpn'])
        if proposed!=src:ops.append(dict(sourceComponentId=sid,beforeSha256=H(canonical(src)),before=src,after=proposed,afterSha256=H(canonical(proposed))))
        result.append(dict(ref=name,sourceComponentId=sid,currentSourceSha256=H(canonical(src)),manufacturerPartNumber=sel['mpn'],nominalSI=sel['nominalSI'],kind=kind,
            pins=[dict(pin=q['pin_number'],sourcePortId=q['source_port_id'],sourcePortSha256=H(canonical(q)),netKey=q['subcircuit_connectivity_map_key'],net=nets[q['subcircuit_connectivity_map_key']]) for q in ps],
            packageId=sel['packageId'],bodyMaxMm=package['bodyMaxMm'],landTemplate=dict(pin1=package['padCentersMm'][0],pin2=package['padCentersMm'][1],padDimensionsMm=package['padDimensionsMm'],bottomTransform='mirror X then proper rotation'),physicalAnchors=anchors,
            placement=None,routeQualified=False,pasteAndMaskQualified=False))
    assert len(ops)==26
    assert collections.Counter(q['kind']for q in result)=={'resistor':27,'capacitor':19}
    return dict(scope=__doc__,producerSha256=H(Path(__file__).read_bytes()),nativeSha256=H(native),catalogueSha256=H(catalog),sourceReviewSha256=cat['sourceReviewSha256'],parts=result,sourceOnlyOperations=ops,
        protectedSourceAndNativeEdits=0,sourcePortMutations=0,placedParts=0,manufacturingHold=True,
        limits=['No native output or placeholder coordinates','Existing RC7 source owners L_ADV_3/C_ADV_3/C_ADV_PIN29 excluded','Current R_VIDEO_OE physical anchors describe held62 only; pending buffered derivative requires explicit rebinding',
        '0402 resistor power/rating remains application-specific; catalogue advanced-mode P70 is not a general-mode guarantee','Existing body/copper/drill/connectivity failures remain','Manufacturer mask/paste, placement, routes, decoupling loop and complete native/CAM checks still required'])

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('native',type=Path);p.add_argument('catalogue',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
    b=a.native.read_bytes();b=gzip.decompress(b)if b[:2]==b'\x1f\x8b'else b
    out=build(b,a.catalogue.read_bytes());a.output.write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(dict(parts=len(out['parts']),sourceOnlyOperations=len(out['sourceOnlyOperations']),anchors=sum(len(q['physicalAnchors'])for q in out['parts']),manufacturingHold=True)))
