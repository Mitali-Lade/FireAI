from pydantic import ValidationError
from .models import TaxInput

def validate_extracted_fields(payload:dict):
    try: return TaxInput(**payload),[]
    except (ValidationError,TypeError) as exc: return None,[str(exc)]

def missing_information_questions(payload:dict)->list[str]:
    q=[]
    if payload.get("age") is None: q.append("How old will you be at any time during this financial year? This affects the old-regime slab and some 80D limits.")
    if payload.get("hra_received",0) and payload.get("rent_paid",0) and payload.get("basic_salary") is None: q.append("What is your annual basic salary (and eligible DA, if any)?")
    if payload.get("hra_received",0) and payload.get("rent_paid",0) and payload.get("metro_city") is None: q.append("Do you live in a metro city for HRA purposes (Delhi, Mumbai, Kolkata or Chennai)?")
    if payload.get("section_80d_self_family",0) and (payload.get("age") is None or payload.get("age")<60) and payload.get("self_family_senior_citizen") is None: q.append("Is any insured person in your self/family health-insurance group a senior citizen (60 or older)?")
    if payload.get("section_80d_parents",0) and payload.get("parents_senior_citizens") is None: q.append("Are your insured parents senior citizens (60 years or older)?")
    return q


def validate_llm_response(response:dict):
    """Validate the facts object while preserving model questions and evidence."""
    facts=response.get("facts",{})
    model,errors=validate_extracted_fields(facts)
    questions=list(response.get("clarification_questions",[]))
    questions.extend(missing_information_questions(facts))
    return model,errors,questions,response.get("evidence_quotes",{})
