#!/usr/bin/env python3
"""Diagnostic branch and connector budgets; no native ADV or hardware pass."""
import json, hashlib
from pathlib import Path
root=Path(__file__).resolve().parent
r=json.loads((root/'rail-drop.json').read_text())
assert r['advLoadHypothesis'] and not r['actualAdvNativeQualified'] and not r['dcFailures']
vin=r['rails']['VIN_5V']; assert abs(sum(vin['sourcePadCurrentA'].values())-vin['currentA'])<1e-6
iout=.270+1.89/(35800*(1-.0045));iq=.001
old_branch=(iout+iq)*3.3/(4.75*.85)
buck=[]
for eta in [1.,.95,.90,.85]:
 replacement=iout*1.806422018348624/(4.75*eta)
 total=vin['currentA']-old_branch+replacement
 buck.append(dict(efficiencyAssumption=eta,buckInputA=replacement,totalVinA=total,overConservative1p8A=total>1.8))
assert all(q['overConservative1p8A'] for q in buck), 'Even ideal buck cannot close this modeled total budget'
rho=1.72e-8*(1+.00393*65)
copper=[]
for current,length,drop in [(.270,.010,.010),(.270,.010,.020),(.040,.044,.010),(.270053,.044,.100)]:
 copper.append(dict(currentA=current,lengthMm=length*1000,allocatedDropMv=drop*1000,innerNominalUm=15.2,minTraceWidthMm=rho*length*current/(15.2e-6*drop)*1000,exclusions='vias, filter DCR, spreading, contact and transient losses'))
result=dict(kind='OLD_GEOMETRY_DIAGNOSTIC_NOT_RELEASE',manufacturingApproval=False,reportSha256=hashlib.sha256((root/'rail-drop.json').read_bytes()).hexdigest(),totalVinA=vin['currentA'],sixContactConservativeRatingA=1.8,perContactRatingA=.3,sourcePadCurrentsA=vin['sourcePadCurrentA'],sourceBoundary=vin['sourcePadBoundary'],contactResistanceMaxOhm=.09,contactResistanceIncluded=False,publishedSharingExceptionAssumed=False,idealEqualShareA=vin['currentA']/6,dedicatedBuckAnalyticCases=buck,branchCopperBudgets=copper,feedbackConstraint='Maintain actual buck feedback source/reference graph and both low/high carrier margins; no feedback retuning modeled',requiredAlternatives=['Explicit lower load envelope with 600mA carrier target retained where feasible','Separately named auxiliary-input variant with backfeed, sequence, connector, ground-return and protection redesign','Manufacturer-published applicable pin-current guidance; no unsupported exception'])
(root/'budget-summary.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
