import pytest
from project_a.tax_engine.models import TaxInput
from project_a.tax_engine.calculator import calculate,round_nearest_10

def test_hra_requires_basic_and_city():
 with pytest.raises(ValueError): TaxInput(annual_salary=1000000,hra_received=100000,rent_paid=120000)
def test_80d_self_family_senior_status_required():
 with pytest.raises(ValueError): TaxInput(annual_salary=1000000,section_80d_self_family=30000,age=30)
def test_80d_senior_cap():
 x=TaxInput(annual_salary=1000000,section_80d_self_family=60000,self_family_senior_citizen=True,age=30)
 assert calculate(x,"old")["chapter_via_deductions"]==50000
def test_age_is_not_guessed_for_old_regime():
 from project_a.tax_engine.calculator import calculate
 x=TaxInput(annual_salary=1000000)
 with pytest.raises(ValueError,match="Age is required"):
  calculate(x,"old")

def test_age_is_required_as_a_clarification():
 from project_a.tax_engine.parser import missing_information_questions
 assert any("How old" in q for q in missing_information_questions({"annual_salary":1000000}))

def test_288a_288b_rounding():
 assert round_nearest_10(104)==100 and round_nearest_10(105)==110

def test_surcharge_marginal_relief_at_first_threshold():
 from project_a.tax_engine.calculator import calculate
 x=TaxInput(annual_salary=5050011,financial_year="2024-25",age=30)
 result=calculate(x,"old")
 assert result["surcharge"] <= 10

def test_rebate_marginal_relief_at_new_regime_threshold_fy25():
 from project_a.tax_engine.calculator import calculate
 x=TaxInput(annual_salary=1275011,financial_year="2025-26")
 result=calculate(x,"new")
 assert result["total_tax"] <= 10

@pytest.mark.parametrize("fy",["2024-25","2025-26"])
@pytest.mark.parametrize("regime",["old","new"])
@pytest.mark.parametrize("threshold",[5000000,10000000,20000000,50000000])
def test_surcharge_marginal_relief_at_every_threshold(fy,regime,threshold):
 from project_a.tax_engine.calculator import calculate
 standard=50000 if regime=="old" else 75000
 at=TaxInput(annual_salary=threshold+standard,age=30,financial_year=fy)
 above=TaxInput(annual_salary=threshold+standard+10,age=30,financial_year=fy)
 at_result=calculate(at,regime);above_result=calculate(above,regime)
 assert above_result["tax_plus_surcharge_before_cess"] <= at_result["tax_plus_surcharge_before_cess"]+10
