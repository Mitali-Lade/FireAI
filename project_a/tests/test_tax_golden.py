import json
from project_a.tax_engine.models import TaxInput
from project_a.tax_engine.calculator import calculate

def test_200_golden_cases_match_reference_oracle():
 cases=json.load(open("project_a/data/tax_cases.json",encoding="utf-8"))
 assert len(cases)>=200
 for case in cases:
  x=TaxInput(**case["facts"],financial_year=case["financial_year"])
  for regime in ("old","new"):
   actual=calculate(x,regime)["total_tax"]
   assert actual==case["expected_tax"][regime],(case["case_id"],regime,actual,case["expected_tax"][regime])
