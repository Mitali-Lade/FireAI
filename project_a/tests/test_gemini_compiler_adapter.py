import json
from project_a.tax_engine.compiler_llm import compile_with_gemini
from project_a.tax_engine.compiled import export_rule_config,compile_rule_document

class FakeResponse:
 def __init__(self,text):self.text=text
class FakeModels:
 def __init__(self,payload):self.payload=payload
 def generate_content(self,**kwargs):return FakeResponse(json.dumps(self.payload))
class FakeClient:
 def __init__(self,payload):self.models=FakeModels(payload)

def test_compiler_adapter_never_self_approves(tmp_path):
 payload=export_rule_config("2024-25")
 payload["review_status"]="human_approved"
 client=FakeClient(payload)
 proposed=compile_with_gemini("source", "2024-25", payload["source_urls"], client)
 assert "review_status" not in proposed
 candidate=tmp_path/"candidate.json"
 saved=compile_rule_document("source",str(candidate),lambda _:proposed)
 assert saved["review_status"]=="pending_human_review"
