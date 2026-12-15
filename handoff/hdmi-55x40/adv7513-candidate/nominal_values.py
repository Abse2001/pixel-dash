"""Parse explicit passive units; annotations never select a default value."""
import re
from decimal import Decimal

def nominal(text, expected_unit):
    match=re.fullmatch(r'([0-9]+(?:\.[0-9]+)?)([pnumkM]?)(F|H|ohm)(?:_[A-Za-z0-9_]+|[0-9.]+%)?',text)
    if not match or match[3]!=expected_unit:
        raise ValueError('Explicit '+expected_unit+' nominal required: '+repr(text))
    factors={'p':'1e-12','n':'1e-9','u':'1e-6','m':'1e-3','':'1','k':'1e3','M':'1e6'}
    return float(Decimal(match[1])*Decimal(factors[match[2]]))

if __name__=='__main__':
    assert nominal('1uF','F')==1e-6
    assert nominal('47nH','H')==47e-9
    assert nominal('887ohm1%','ohm')==887
    assert nominal('10uF_effective_capacitance_review','F')==10e-6
    for text,unit in [('100n','F'),('ferrite','H'),('10uF','H'),('1uFgarbage','F')]:
        try:nominal(text,unit)
        except ValueError:pass
        else:raise AssertionError('Accepted ambiguous passive: '+text)
    print('Explicit-unit examples and ambiguous/unit-mismatch negative controls PASS')
