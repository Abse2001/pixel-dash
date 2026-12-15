#!/usr/bin/env python3
"""Reproduce the archived thermal screen; optional measured junction bound check."""
import argparse, hashlib, json, math, pathlib
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--dc-report',type=pathlib.Path,required=True)
p.add_argument('--measurement',type=pathlib.Path)
a=p.parse_args();dc=json.loads(a.dc_report.read_bytes())
assert dc['mode']=='1.8' and dc['circuitSha256']=='850e9f8cc33b0cdf3b561b5e075b5fe397d9cb824be2870e47b9d67b235aee33'
vin=dc['rails']['VDD_3V3']['highNoLoad'];vout=dc['rails']['GPIO_1V8']['lowAtReference']
load=dc['rails']['GPIO_IO']['currentA'];ground=.001;theta=100.2;ambient=85.;limit=125.
pass_power=(vin-vout)*load;ground_power=vin*ground;power=pass_power+ground_power
estimated=ambient+theta*power
r=dict(scope='Screen arithmetic and measurement-bound gate only; no physical qualification or manufacturing approval.',
       fittedPart='TLV75518PDRVR',dcReportSha256=hashlib.sha256(a.dc_report.read_bytes()).hexdigest(),
       dcCircuitSha256=dc['circuitSha256'],inputCeilingV=vin,regulatorOutputFloorV=vout,
       outputLoadA=load,groundCurrentAllowanceA=ground,passDeviceDissipationW=pass_power,
       groundCurrentDissipationW=ground_power,totalDissipationW=power,
       assumedJedecThetaJaCPerW=theta,ambientC=ambient,recommendedJunctionLimitC=limit,
       estimatedJunctionC=estimated,marginC=limit-estimated,
       screenWithinRecommendedJunctionLimit=estimated<=limit,
       exactlyMatchesArchivedEstimate=abs(estimated-129.14021170713863)<1e-10,
       zeroMarginRequiredEffectiveThetaCPerW=(limit-ambient)/power,
       measuredJunctionUpperBoundRequiredC=limit,
       assumptions=['JEDEC reference thermal resistance is not the mounted board thermal path.',
                    '1 mA loaded ground current is an engineering allowance, not a guaranteed loaded-corner maximum.',
                    'Regulator output reference voltage is used; remote copper loss is not double-counted as LDO heat.'],
       datasheet='https://www.ti.com/lit/ds/symlink/tlv755p.pdf',datasheetRevision='SBVS320D September 2024',
       manufacturingApproval=False,physicalEvidencePassed=False)
if a.measurement:
    m=json.loads(a.measurement.read_bytes());errors=[]
    def number(key):
        value=m.get(key)
        if isinstance(value,bool) or not isinstance(value,(float,int)) or not math.isfinite(value):
            errors.append(key+' missing/nonfinite');return None
        return value
    tj=number('estimatedJunctionC');uncertainty=number('uncertaintyC');ta=number('ambientC')
    if uncertainty is not None and uncertainty<0:errors.append('negative uncertainty')
    if ta is not None and ta<ambient:errors.append('ambient below screened corner')
    if tj is not None and uncertainty is not None and tj+uncertainty>limit:errors.append('junction upper bound exceeds 125 C')
    for field in ['boardSerial','fittedPart','measurementMethod','uncertaintyBasis','powerCornerEvidence','cornerCoverage']:
        if not m.get(field):errors.append(field+' missing')
    if m.get('fittedPart')!='TLV75518PDRVR':errors.append('different fitted part')
    file=m.get('captureFile');digest=m.get('captureSha256');capture=a.measurement.parent/file if isinstance(file,str) else None
    if capture is None or not capture.is_file():errors.append('capture missing')
    elif hashlib.sha256(capture.read_bytes()).hexdigest()!=digest:errors.append('capture hash mismatch')
    r['measurementBoundCheck']=dict(passed=not errors,errors=errors,
        scope='Numerical bound and record integrity only; independent review must validate method, actual power and production corners.')
print(json.dumps(r,indent=2))
raise SystemExit(1 if a.measurement and errors else 0)
