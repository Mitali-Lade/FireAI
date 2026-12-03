import pytest
from project_a.tax_engine.models import TaxInput
from project_a.tax_engine.calculator import calculate, compare

@pytest.mark.parametrize("income,expected",[(300000,0),(700000,16250),(1000000,42500),(1200000,68750),(1500000,125000)])
def test_new_regime_fy2425_taxable_income(income,expected):
    # FY24-25 new slabs; rebate is applied only at <=7L.
    result=calculate(TaxInput(annual_salary=income,financial_year="2024-25",age=30),"new")
    assert result["tax_before_rebate"]==expected

def test_standard_deduction_new_fy2425():
    result=calculate(TaxInput(annual_salary=1000000,age=30),"new")
    assert result["standard_deduction"]==75000

def test_missing_hra_facts_rejected():
    with pytest.raises(ValueError): TaxInput(annual_salary=1000000,hra_received=100000,rent_paid=120000)

def test_compare_returns_both_regimes():
    out=compare(TaxInput(annual_salary=1500000,age=30))
    assert set(out)=={"old","new","recommended_regime","tax_saving"}
