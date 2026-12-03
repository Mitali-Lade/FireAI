import pytest
from project_a.tax_engine.models import TaxInput
from project_a.tax_engine.calculator import calculate

@pytest.mark.parametrize("fy",["2024-25","2025-26"])
@pytest.mark.parametrize("regime",["old","new"])
@pytest.mark.parametrize("income",[0,1,249999,250000,250001,299999,300000,300001,399999,400000,400001,499999,500000,500001,699999,700000,700001,799999,800000,800001,999999,1000000,1000001,1199999,1200000,1200001,1499999,1500000,1500001,1599999,1600000,1600001,1999999,2000000,2000001,2399999,2400000,2400001,4999999,5000000,5000001,9999999,10000000,10000001,19999999,20000000,20000001,49999999,50000000,50000001,100000000])
def test_generated_threshold_cases(fy,regime,income):
    result=calculate(TaxInput(annual_salary=income,financial_year=fy,age=30),regime)
    assert result["total_tax"]>=0
    assert result["taxable_income"]>=0
    assert result["cess"]>=0
