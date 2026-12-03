"""Three approaches for controlled comparison; LLM outputs are not tax-authoritative."""
import os,json
from dotenv import load_dotenv
load_dotenv()
from .calculator import calculate
from .compiled import run_compiled
from .models import TaxInput

def hand_coded(x:TaxInput,regime:str)->dict: return calculate(x,regime)
def query_time_llm(x:TaxInput,regime:str,law_context:str,client=None)->dict:
    if client is None:
        from google import genai
        client=genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    prompt=("Calculate Indian salary-only tax for the stated FY. Return JSON: total_tax, taxable_income, "
      "calculation_steps, cited_clauses. Do not infer missing facts. This is an experimental comparator.\n"
      f"REGIME={regime}\nFACTS={x.model_dump_json()}\nLAW={law_context}")
    response=client.models.generate_content(model=os.getenv("GEMINI_MODEL","gemini-3.8-flash"),contents=prompt,
      config={"response_mime_type":"application/json"})
    result=json.loads(response.text)
    usage=getattr(response,"usage_metadata",None)
    result["usage"]={"prompt_tokens":getattr(usage,"prompt_token_count",0) or 0,
      "output_tokens":getattr(usage,"candidates_token_count",0) or 0}
    result["implementation"]="query_time_llm"
    return result
def compiled_rules(x:TaxInput,regime:str,compiled_path:str,allow_test_fixture:bool=False)->dict: return run_compiled(x,regime,compiled_path,allow_test_fixture)
