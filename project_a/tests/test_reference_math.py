from decimal import Decimal,ROUND_HALF_UP
import pytest
from project_a.tax_engine.rules import RULESETS
from project_a.tax_engine.calculator import slab_tax

def independent_reference(income,slabs):
    lower=0; total=Decimal(0)
    for slab in slabs:
        upper=slab.upper if slab.upper is not None else income
        part=max(0,min(income,upper)-lower)
        total += Decimal(part)*Decimal(slab.rate)/Decimal(10000)
        if slab.upper is None or income<=slab.upper: break
        lower=slab.upper
    return int(total.quantize(Decimal("1"),rounding=ROUND_HALF_UP))

@pytest.mark.parametrize("fy",["2024-25","2025-26"])
@pytest.mark.parametrize("regime",["old","new"])
@pytest.mark.parametrize("income",range(0,5_000_001,25000))
def test_slab_math_against_independent_decimal_oracle(fy,regime,income):
    rules=RULESETS[fy]
    slabs=rules.new_slabs if regime=="new" else rules.old_slabs_general
    assert slab_tax(income,slabs)==independent_reference(income,slabs)
