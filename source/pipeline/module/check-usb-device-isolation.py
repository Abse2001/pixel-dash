"""Verify intentional analog USB-ID isolation from the official carrier divider.

AM335x SPRS717L: USB0_ID must see ground (<10 ohm) or open (>100 kohm),
never an external voltage source. CM4IO R8/R11 generate about 2.5 V at pin101.
The module is peripheral-only: retain both existing stubs and drill, with a cut
in the unlocked control trace. Saved USB0_D+/D- copper is unchanged.
"""
from pathlib import Path
import gzip,hashlib,json
from shapely.geometry import LineString,Polygon
R=Path(__file__).resolve().parent
old=json.loads(gzip.decompress((R/'frozen-inputs/baseline-model.json.gz').read_bytes()))['routes']['nets']['USB0_ID']
routes=json.loads((R/'routes.json').read_text())['nets']
p=json.loads((R/'plan.json').read_text());m=json.loads((R/'cm4/cm4-map.json').read_text())
a,b=routes['USB0_ID'],routes['USB_ID_CARRIER']
assert p['ballNet']['U1.P16']=='USB0_ID'
assert a['internal'] and (a['conn'],a['pin'])==('U1','P16') and not a['vias']
assert (b['conn'],b['pin'])==('J2','pin1') and b['ball'] is None and b['vias']==old['vias']
assert m['pins']['101']['net']=='USB_ID_CARRIER' and m['pins']['101']['ball'] is None
assert len(a['segs'])==len(b['segs'])==1
pa,pb=a['segs'][0]['pts'],b['segs'][0]['pts'];original=old['segs'][0]['pts']
assert pa==original[:6]+[dict(x=-40,y=9.5)]
assert pb==[dict(x=-40,y=9)]+original[6:]
assert a['segs'][0]['layer']==b['segs'][0]['layer']=='top'
# Inspect independently reconstructed manufactured metal, not just route records.
q=json.loads((R/'dist/exact-native-connectivity.json').read_text())
assert q['pass_'] and q['circuitSha256']==hashlib.sha256((R/'dist/module.circuit.json').read_bytes()).hexdigest()
g={row['net']:row['groups'] for row in q['components']}
assert len(g['USB0_ID'])==len(g['USB_ID_CARRIER'])==1
assert g['USB0_ID'][0]['pads']==['U1.P16']
assert g['USB_ID_CARRIER'][0]['pads']==['J2.pin1']
def shape(row):return Polygon([(x['x'],x['y']) for x in row['outer']], [[(x['x'],x['y']) for x in h] for h in row['holes']])
gaps=[shape(x).distance(shape(y)) for x in g['USB0_ID'][0]['pours'] for y in g['USB_ID_CARRIER'][0]['pours'] if x['layer']==y['layer']]
assert min(gaps)>=.399999
report=dict(passed=True,checkerSha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),circuitSha256=q['circuitSha256'],minimumCopperGapMm=min(gaps),cpuId='open, peripheral-only; no external voltage/pull-up',carrierPin101='carrier-only stub, isolated from all AM3354 pads',unchangedDrills=True,usbHostHubSupported=False,benchInsulationAndEnumerationRequired=True)
(R/'dist/usb-device-isolation.json').write_text(json.dumps(report,indent=2)+'\n')
print('PASS: AM3354 USB0_ID open; carrier pin101 isolated by %.3f mm; all original drills retained.'%min(gaps))
