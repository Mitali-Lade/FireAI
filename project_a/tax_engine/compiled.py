"""LLM-compiled rule execution: reviewed JSON is loaded into typed rule objects."""
import json
from pathlib import Path
from dataclasses import asdict
from .models import TaxInput
from .calculator import calculate
from .rules import RULESETS,Slab,TaxYearRules

def export_rule_config(fy:str)->dict:
    r=RULESETS[fy]
    return {"financial_year":r.fy,"review_status":"test_fixture",
      "reviewed_by":"not legally approved; generated from repository rule configuration",
      "source_clauses":["115BAC","87A","10(13A)","16(ia)","80C","80CCD(1B)","80D","24(b)","2(11A)"],
      "source_urls":["https://www.indiabudget.gov.in/budget2024-25/doc/Finance_Bill.pdf","https://www.indiabudget.gov.in/budget2025-26/doc/Finance_Bill.pdf","https://www.incometax.gov.in/iec/foportal/help/individual/return-applicable-3"],
      "rule_parameters":{
       "old_slabs_general":[asdict(x) for x in r.old_slabs_general],
       "old_slabs_senior":[asdict(x) for x in r.old_slabs_senior],
       "old_slabs_super_senior":[asdict(x) for x in r.old_slabs_super_senior],
       "new_slabs":[asdict(x) for x in r.new_slabs],
       "standard_old":r.standard_old,"standard_new":r.standard_new,
       "rebate_old_limit":r.rebate_old_limit,"rebate_old_max":r.rebate_old_max,
       "rebate_new_limit":r.rebate_new_limit,"rebate_new_max":r.rebate_new_max,
       "surcharge_thresholds":[list(x) for x in r.surcharge_thresholds],
       "max_surcharge_new":r.max_surcharge_new,"cess_bp":r.cess_bp}}

def compile_rule_document(source_text:str,output_path:str,compiler_callable):
    """Generate a candidate only. The model cannot approve its own rule output."""
    payload=compiler_callable(source_text)
    payload["review_status"]="pending_human_review"
    if not payload.get("source_clauses") or not payload.get("source_urls"):
        raise ValueError("Compiler output must include legal clauses and source URLs")
    _rules_from_payload(payload) # strict structural validation
    Path(output_path).write_text(json.dumps(payload,indent=2),encoding="utf-8")
    return payload

def approve_rule_document(candidate_path:str,approved_path:str,reviewer:str):
    """Explicit human gate; reviewer identity is supplied by the release operator."""
    if not reviewer or not reviewer.strip(): raise ValueError("Reviewer identity is required")
    doc=json.loads(Path(candidate_path).read_text(encoding="utf-8"))
    if doc.get("review_status")!="pending_human_review": raise ValueError("Not a pending candidate")
    _rules_from_payload(doc)
    doc["review_status"]="human_approved"
    doc["reviewed_by"]=reviewer.strip()
    Path(approved_path).write_text(json.dumps(doc,indent=2),encoding="utf-8")
    return doc

def _rules_from_payload(doc):
    p=doc["rule_parameters"]
    def slabs(name): return tuple(Slab(**x) for x in p[name])
    return TaxYearRules(fy=doc["financial_year"],old_slabs_general=slabs("old_slabs_general"),
      old_slabs_senior=slabs("old_slabs_senior"),old_slabs_super_senior=slabs("old_slabs_super_senior"),
      new_slabs=slabs("new_slabs"),standard_old=p["standard_old"],standard_new=p["standard_new"],
      rebate_old_limit=p["rebate_old_limit"],rebate_old_max=p["rebate_old_max"],
      rebate_new_limit=p["rebate_new_limit"],rebate_new_max=p["rebate_new_max"],
      surcharge_thresholds=tuple(tuple(x) for x in p["surcharge_thresholds"]),
      max_surcharge_new=p["max_surcharge_new"],cess_bp=p["cess_bp"])

def run_compiled(x:TaxInput,regime:str,compiled_path:str,allow_test_fixture:bool=False)->dict:
    doc=json.loads(Path(compiled_path).read_text(encoding="utf-8"))
    allowed={"human_approved"}
    if allow_test_fixture: allowed.add("test_fixture")
    if doc.get("review_status") not in allowed or doc.get("financial_year")!=x.financial_year:
        raise ValueError("Compiled ruleset is unapproved or for the wrong FY")
    if doc.get("review_status")=="human_approved" and not doc.get("reviewed_by"):
        raise ValueError("Approved ruleset must identify its human reviewer")
    rules=_rules_from_payload(doc)
    return calculate(x,regime,rules_override=rules)
