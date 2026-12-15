#!/usr/bin/env python3
"""Bounded ideal-source LC screening, not mounted regulator/receiver qualification."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import numpy as np
from scipy.linalg import eig

p = argparse.ArgumentParser()
p.add_argument('carrier_corner_contract')
p.add_argument('output')
a = p.parse_args()
raw = Path(a.carrier_corner_contract).read_bytes()
assert hashlib.sha256(raw).hexdigest() == '18630a4f3c321c8c6d0c018436756416fc9e74bde03061e236c386efcb3a45de'
src = json.loads(raw)['caseScreens'][1]
lo, hi = src['sourceLowV'], src['sourceHighV']
# 5mA is the preserved engineering allocation, not an ADI universal maximum.
# Additional71.6uA bounds the existing downstream monitor divider at3.45V.
load = .005 + .0000716
times = np.r_[0., np.geomspace(1e-9, .01, 10001)]
results = []
for l, c, temp, rd, vin in itertools.product([8e-6,12e-6], [.5e-6,1e-6,5e-6,12e-6], [25.,125.], [0.,10.], [lo,hi]):
    # DCR is specified only at25C. This copper model is a sensitivity,
    # not an independent hot-DCR or saturation guarantee.
    dcr = .306 * (1 + .00393 * (temp-25))
    # Explicit20mOhm engineering route allocation; not a native extraction.
    resistance = rd + dcr + .020
    matrix = np.array([[-resistance/l,-1/l],[1/c,0.]])
    lam, vec = eig(matrix)
    inv = np.linalg.inv(vec)
    zeta = resistance/2*np.sqrt(c/l)
    for case, initial_i, initial_v, final_i in [('startup',0.,0.,load),
                                              ('load_on',0.,vin,load),
                                              ('load_release',load,vin-resistance*load,0.)]:
        target = np.array([final_i,vin-resistance*final_i])
        weights = inv @ (np.array([initial_i,initial_v])-target)
        state = (vec @ (weights[:,None]*np.exp(lam[:,None]*times[None,:]))).real + target[:,None]
        assert np.isfinite(state).all()
        voltage, current = state[1], state[0]
        steady = float(target[1])
        after = times>=.002
        results.append(dict(case=case,L_H=l,Ceffective_F=c,temperatureSensitivityC=temp,
                            addedSeriesOhm=rd,inductorDcrSensitivityOhm=dcr,
                            sourceV=vin,loadAllocationA=load,dampingRatio=zeta,
                            minV=float(voltage.min()),maxV=float(voltage.max()),
                            steadyV=steady,peakInductorA=float(np.max(np.abs(current))),
                            after2msMaxErrorV=float(np.max(np.abs(voltage[after]-steady))),
                            peakAddedResistorW=float(np.max(current**2*rd))))
def summary(rd):
    rows=[q for q in results if q['addedSeriesOhm']==rd]
    return dict(cases=len(rows),minimumDampingRatio=min(q['dampingRatio']for q in rows),
                maximumStartupV=max(q['maxV']for q in rows if q['case']=='startup'),
                minimumSteadyV=min(q['steadyV']for q in rows),
                maximumAfter2msErrorV=max(q['after2msMaxErrorV']for q in rows),
                allSteadyInsideAdiRange=all(3.15<=q['steadyV']<=3.45 for q in rows),
                anyStartupAboveAdiMaximum=any(q['case']=='startup' and q['maxV']>3.45 for q in rows))
bare,damped=summary(0.),summary(10.)
assert bare['anyStartupAboveAdiMaximum']
assert damped['minimumDampingRatio']>1 and not damped['anyStartupAboveAdiMaximum'] and damped['allSteadyInsideAdiRange']
# This rejects the attractive10Ohm0402 adoption for two independent reasons.
# Existing PG maximum is peer-replayed from its unchanged40k7/7k5 network.
pg_max=3.238477
fault_w=hi**2/10.
assert damped['minimumSteadyV']<pg_max and fault_w>.130
out=dict(scope=__doc__,producerSha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
         carrierContractSha256=hashlib.sha256(raw).hexdigest(),
         sourcePreLimiterV=[lo,hi],sourceNotPostLimiterCarrier=True,
         receiver3V3AllowedV=[3.15,3.45],receiverEngineeringAllocationA=.005,
         downstreamPgDividerBoundA=.0000716,hotDcrIsCopperSensitivityOnly=True,
         routeResistanceAllocationOhm=.020,capEffectiveBoundsAreRequirementsNotGuarantees=True,
         bareFilter=bare,unadopted10OhmFilter=damped,
         tenOhmRejected=dict(existingPgThresholdMaxV=pg_max,
                             lowestSteadyToPgMarginV=damped['minimumSteadyV']-pg_max,
                             sustainedShortIdealSourcePowerW=fault_w,
                             exceeds0402P70W=.130,adoptionAllowed=False),
         cases=results,
         limits=['Ideal bounded source and linear inductance/current sink only; no actual LDO startup or short simulation',
                 'A fullstep stimulus is a stress case, not a measured LT3041 waveform',
                 'No guaranteed hot/aged Ceff, hot DCR, saturation or board thermal proof',
                 'Bare LC result requires startup/damping qualification;10Ohm remains rejected despite better normal model',
                 'Source, current-native geometry, PG contract and actual export must change together for any later adoption'],
         manufacturingHold=True)
Path(a.output).write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(dict(bare=bare,tenOhm=damped,rejected=out['tenOhmRejected'])))
