#!/usr/bin/env python3
"""Source-only synthetic controls; no geometry generation or procurement approval."""
import copy,importlib.util,json
from pathlib import Path
here=Path(__file__).resolve().parent;spec=importlib.util.spec_from_file_location('proposal',here/'build-proposal.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);catalog=json.loads((here/'passive-catalog.proposed.json').read_bytes());intent=json.loads((here.parent/'component-consistency/inputs/current-adv63-intent.json').read_bytes());m.validate(catalog,intent)
def item(c,kind):return next(s for s in c['selections'] if s['kind']==kind)
tests=[('out-of-range family order code',lambda c:item(c,'resistor').update(mpn='TNPW0402402KBEED'),'range exceeded'),('Pb-bearing termination cannot silently substitute',lambda c:item(c,'resistor').update(mpn='TNPW0402887RBETP'),'Pb-free'),('wrong resistor order code nominal',lambda c:item(c,'resistor').update(mpn='TNPW040210K0BEED'),'MPN/value'),('wrong capacitor nominal',lambda c:item(c,'capacitor').update(nominalSI=1e-6),'Nominal mismatch'),('unjustified hot Ceff',lambda c:item(c,'capacitor').update(effectiveCapacitanceQualified=True),'hot Ceff'),('ferrite not power-inductor equivalent',lambda c:item(c,'power-inductor').update(mpn='MPZ1005S900HT000'),'power inductor'),('missing passive selection',lambda c:c['selections'].pop(),'cohort')];rows=[]
for name,edit,reason in tests:
 fixture=copy.deepcopy(catalog);edit(fixture)
 try:m.validate(fixture,intent)
 except ValueError as e:assert reason in str(e),(name,e)
 else:raise AssertionError('Accepted invalid proposal: '+name)
 rows.append({'test':name,'rejectedForExpectedReason':True,'syntheticFixtureOnly':True})
print(json.dumps(rows,indent=2))
