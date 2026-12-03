from project_a.tax_engine.models import TaxInput
from project_a.tax_engine.calculator import calculate
from project_a.tax_engine.compiled import run_compiled

def test_compiled_matches_hand_rules():
 for fy in ["2024-25","2025-26"]:
  x=TaxInput(annual_salary=1800000,financial_year=fy,age=30)
  for regime in ["old","new"]:
   path=f"project_a/data/compiled_rules/{fy}.json"
   assert run_compiled(x,regime,path,allow_test_fixture=True)==calculate(x,regime)
