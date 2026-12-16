#!/usr/bin/env python3
"""Independent dimension-strict nominal metadata comparison, no electrical waiver."""
from pathlib import Path
from decimal import Decimal
import json,gzip,hashlib,csv,re,subprocess,sys
P=Path(__file__).parent;R=P.resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest();raw=gzip.decompress(Path('/workspace/hdmi-ms-connector-paste-v1/candidate.circuit.json.gz').read_bytes());assert H(raw)=='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6';n={q['name']:q for q in json.loads(raw) if q['type']=='source_component'};bom=R/'handoff/hdmi-55x40/ms7210-minimal-clearance/exact-sourcing/assembly-overlay-replay/bom.csv';assert H(bom.read_bytes())=='fde5bc230da9ff4c07848cad46c8a2231bfc7b4e3b187a34322d77c840529c33';scales={k:Decimal(v) for k,v in {'':'1','p':'1e-12','n':'1e-9','u':'1e-6','m':'1e-3','k':'1e3','K':'1e3','M':'1e6','G':'1e9'}.items()};units={'resistance':['Ω','Ω','ohm'],'capacitance':['F'],'inductance':['H']}
def number(value,kind,unitRequired):
 if isinstance(value,(int,float)) and not isinstance(value,bool):assert not unitRequired;return Decimal(str(value))
 text=value.replace('µ','u').replace('μ','u').replace(' ','');matches=[u for u in units[kind] if text.endswith(u)];assert matches or not unitRequired
 if matches:text=text[:-len(max(matches,key=len))]
 m=re.fullmatch(r'([0-9]+(?:\.[0-9]*)?(?:[eE][+-]?[0-9]+)?)([pnumkKMG]?)',text);assert m,(value,kind)
 return Decimal(m[1])*scales[m[2]]
rows=[];untyped=[]
for r in csv.DictReader(bom.open()):
 src=n[r['Designator']];q=json.loads((P/(r['LCSC Part #']+'-product.json')).read_text());assert q['sku']==r['LCSC Part #'] and q['mpn']==r['Manufacturer Part']==src['manufacturer_part_number'];props={v['name']:v['value'] for v in q.get('additionalProperty',[])}
 for field,label in [('resistance','Resistance'),('capacitance','Capacitance'),('inductance','Inductance')]:
  if field not in src:continue
  a=number(src[field],field,False);b=number(props[label],field,True);assert a.is_finite() and b.is_finite() and a>=0 and b>=0;assert a==b or abs(a-b)<=max(abs(a),abs(b))*Decimal('1e-12');rows.append((r['Designator'],field));break
 else:
  if any(k in props for k in ['Resistance','Capacitance','Inductance']):untyped.append(r['Designator'])
assert len(rows)==233 and set(untyped)=={'C_CARRIER_HOLD','R_CARRIER_DUMP'}
controls=[]
for v,k in [('1uH','capacitance'),('1..0uF','capacitance'),('10kF','resistance')]:
 try:number(v,k,True)
 except (AssertionError,ValueError):controls.append({'value':v,'expectedField':k,'rejected':True})
 else:raise AssertionError('wrong dimension accepted')
up=json.loads((P/'native-passive-nominals.json').read_text());fresh=json.loads(subprocess.check_output([sys.executable,str(P/'check-passive-nominals.py'),'--native','/workspace/hdmi-ms-connector-paste-v1/candidate.circuit.json.gz','--bom',str(bom)]));assert fresh==up;assert up['typedPassivesCompared']==233 and up['allTypedNominalsMatch'];assert {(q['reference'],q['field']) for q in up['rows']}==set(rows)
out={'passed':True,'nativeSha256':H(raw),'bomSha256':H(bom.read_bytes()),'typedNominalCount':233,'all233DimensionStrictDecimalComparisonsMatch':True,'upstreamReplayReportFieldsEqual':True,'customUntypedReferences':sorted(untyped),'floatingFormattingAllowanceRelative':'1e-12, solely decimal/binary metadata formatting; not electrical tolerance','controls':controls,'scope':'Catalogue nominal consistency only; no dielectric/bias/thermal/current/pulse/ESR/tolerance qualification or source edits.','reviewerSha256':H(Path(__file__).read_bytes())};(P/'recovery-nominal-peer.json').write_text(json.dumps(out,indent=2)+'\n');print('PASS233dimension-strictDecimalnominals/2explicituntyped/3controls')
