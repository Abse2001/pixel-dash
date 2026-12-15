#!/usr/bin/env python3
"""Repeatable voltage/thermal sensitivities, not production-corner qualification."""
import json,pathlib
p=pathlib.Path(__file__).with_name('voltage-thermal-corners.json');r=json.loads(p.read_text())
rt=r['upperResistor']['ohm'];rb=r['lowerResistor']['ohm'];delta=r['resistorTolerance']+r['resistorTcrPerK']*r['temperatureOffsetK']+r['agingEngineeringAllowance'];i=r['outputLoadBudgetA'];v=.55;ref=r['referenceToleranceAt125C'];bias=r['maxFeedbackBiasA'];line=r['lineRegulationBoundV']
for multiple in [1,2]:
 lo=v*(1-ref)*(1+rt*(1-delta)/(rb*(1+delta)))-bias*rt*(1+delta)-line-.03*multiple*i
 hi=v*(1+ref)*(1+rt*(1+delta)/(rb*(1-delta)))+bias*rt*(1+delta)+line+.03*multiple*i
 actual=r['selectedLoadCases'][str(multiple)]
 assert abs(actual['sourceLowV']-lo)<1e-12 and abs(actual['sourceHighV']-hi)<1e-12
 print(multiple,'load-regulation sensitivity',lo,hi,'physical qualification false')
