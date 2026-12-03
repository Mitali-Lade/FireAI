"""Gemini adapter that proposes a typed rules JSON document; it never approves it."""
import json,os
from dotenv import load_dotenv
load_dotenv()

REQUIRED_PROMPT="""You are a tax-law extraction assistant. Extract ONLY rules explicitly stated in the supplied official legal text. Return valid JSON with exactly these keys: financial_year, source_clauses, source_urls, rule_parameters. rule_parameters must include old_slabs_general, old_slabs_senior, old_slabs_super_senior, new_slabs (each slab has upper integer or null and rate integer basis points), standard_old, standard_new, rebate_old_limit, rebate_old_max, rebate_new_limit, rebate_new_max, surcharge_thresholds (pairs of income threshold and rate basis points), max_surcharge_new, cess_bp. Do not invent missing provisions. If the source does not establish a parameter, return null and explain in an additional `unresolved_items` array. Never include review_status or claim human approval. Preserve clause references and official source URLs. Financial year: {fy}."""

def compile_with_gemini(source_text:str,financial_year:str,source_urls:list[str],client=None)->dict:
    if client is None:
        from google import genai
        key=os.getenv("GEMINI_API_KEY")
        if not key: raise RuntimeError("Set GEMINI_API_KEY to compile legal rules")
        client=genai.Client(api_key=key)
    prompt=REQUIRED_PROMPT.format(fy=financial_year)+"\nOFFICIAL SOURCE URLS="+json.dumps(source_urls)+"\nSOURCE TEXT:\n"+source_text
    response=client.models.generate_content(model=os.getenv("GEMINI_MODEL","gemini-3.8-flash"),contents=prompt,
      config={"response_mime_type":"application/json"})
    payload=json.loads(response.text)
    payload["financial_year"]=financial_year
    payload["source_urls"]=source_urls
    payload.pop("review_status",None)
    payload.pop("reviewed_by",None)
    return payload
