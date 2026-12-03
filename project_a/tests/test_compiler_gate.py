import json,pytest
from project_a.tax_engine.compiled import export_rule_config,compile_rule_document,approve_rule_document,run_compiled
from project_a.tax_engine.models import TaxInput

def test_llm_compiler_cannot_self_approve(tmp_path):
 source=tmp_path/"candidate.json";approved=tmp_path/"approved.json"
 payload=export_rule_config("2024-25")
 candidate=compile_rule_document("official law text",str(source),lambda _:payload)
 assert candidate["review_status"]=="pending_human_review"
 with pytest.raises(ValueError): run_compiled(TaxInput(annual_salary=1000000,age=30),"old",str(source))
 approved_doc=approve_rule_document(str(source),str(approved),"reviewer@example.test")
 assert approved_doc["review_status"]=="human_approved"
 assert run_compiled(TaxInput(annual_salary=1000000,age=30),"old",str(approved))["total_tax"]>=0
