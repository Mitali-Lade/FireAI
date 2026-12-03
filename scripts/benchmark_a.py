"""Repeatability/latency benchmark. Query-time Gemini runs only when configured."""
import json,os,time,statistics,hashlib,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from project_a.tax_engine.models import TaxInput
from dotenv import load_dotenv
load_dotenv()
from project_a.tax_engine.implementations import hand_coded,compiled_rules,query_time_llm
from project_a.tax_engine.rag import TaxLawRetriever

def summarize(samples):
 s=sorted(samples);return {"p50_ms":round(statistics.median(s)*1000,3),"p95_ms":round(s[min(len(s)-1,int(.95*len(s)))]*1000,3)}
def main():
 x=TaxInput(annual_salary=1800000,financial_year="2024-25",age=30)
 out={"input":x.model_dump(),"repetitions":10,"implementations":{}}
 for name,fn in [("hand_coded",lambda:hand_coded(x,"new")),("compiled_rules",lambda:compiled_rules(x,"new",str(ROOT/"project_a/data/compiled_rules/2024-25.json"),allow_test_fixture=True))]:
  vals=[];times=[]
  for _ in range(10):
   t=time.perf_counter();vals.append(fn());times.append(time.perf_counter()-t)
  out["implementations"][name]={**summarize(times),"deterministic":len({json.dumps(v,sort_keys=True) for v in vals})==1,"cost_per_1000_requests_usd":0,"accuracy_vs_hand_coded":all(v==vals[0] for v in vals)}
 if os.getenv("GEMINI_API_KEY"):
  retriever=TaxLawRetriever(str(ROOT/"project_a/data/law_corpus.json"))
  context=retriever.format_context(retriever.retrieve("new regime salary tax slabs standard deduction section 87A rebate cess surcharge",x.financial_year,5))
  vals=[];times=[]
  for _ in range(10):
   t=time.perf_counter();vals.append(query_time_llm(x,"new",context));times.append(time.perf_counter()-t)
  inp=sum(v.get("usage",{}).get("prompt_tokens",0) for v in vals);outtok=sum(v.get("usage",{}).get("output_tokens",0) for v in vals)
  pin=os.getenv("GEMINI_INPUT_USD_PER_1M");pout=os.getenv("GEMINI_OUTPUT_USD_PER_1M")
  cost=((inp*float(pin)+outtok*float(pout))/1_000_000*1000/10) if pin is not None and pout is not None else None
  out["implementations"]["query_time_llm"]={**summarize(times),"deterministic":len({json.dumps(v,sort_keys=True) for v in vals})==1,"accuracy_vs_hand_coded":all(v.get("total_tax")==hand_coded(x,"new").get("total_tax") for v in vals),"input_tokens_10_calls":inp,"output_tokens_10_calls":outtok,"estimated_cost_per_1000_requests_usd":cost,"pricing_note":"Set GEMINI_INPUT_USD_PER_1M and GEMINI_OUTPUT_USD_PER_1M for current paid-tier estimate; free-tier usage may be $0 within quota."}
 else: out["implementations"]["query_time_llm"]={"status":"not_run","reason":"Set GEMINI_API_KEY in .env to run the Gemini query-time experiment"}
 out["ruleset_sha256"]=hashlib.sha256((ROOT/"project_a/tax_engine/rules.py").read_bytes()).hexdigest()
 Path("results/benchmark_a.json").write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
if __name__=="__main__":main()
