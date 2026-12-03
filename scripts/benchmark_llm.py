"""Small optional Gemini pilot: one corrupted + one clean batch per problem variant.
This is a smoke benchmark, not statistically sufficient for final recall claims.
"""
import json,os,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from dotenv import load_dotenv
load_dotenv()
from project_b.injector import inject
from project_b.detectors.llm import review_batch_with_llm
from scripts.benchmark_b import clean_batch,PROBLEMS

def main():
 if not os.getenv("GEMINI_API_KEY"): raise SystemExit("Set GEMINI_API_KEY in .env first")
 base=clean_batch();results={};total_in=total_out=0
 for problem in PROBLEMS:
  if problem=="pii_text":
   results[problem]={"status":"skipped_by_privacy_design","reason":"PII must be detected with local DLP; never send raw PII to an LLM"};continue
  rate=.25 if problem=="null_spike" else .05
  row={}
  for kind,df in [("corrupt",inject(base,problem,rate,17)),("clean",base.copy())]:
   start=time.perf_counter();answer=review_batch_with_llm(df,problem);elapsed=(time.perf_counter()-start)*1000
   row[kind]={"detected":bool(answer.get("detected")),"rationale":answer.get("rationale"),"confidence":answer.get("confidence"),"latency_ms":round(elapsed,2),"usage":answer.get("usage",{})}
   total_in+=row[kind]["usage"].get("prompt_tokens",0);total_out+=row[kind]["usage"].get("output_tokens",0)
  row["pilot_hit"]=row["corrupt"]["detected"]
  row["pilot_false_alarm"]=row["clean"]["detected"]
  results[problem]=row
 pin=os.getenv("GEMINI_INPUT_USD_PER_1M");pout=os.getenv("GEMINI_OUTPUT_USD_PER_1M")
 cost=((total_in*float(pin)+total_out*float(pout))/1_000_000) if pin is not None and pout is not None else None
 out={"protocol":"one corrupt and one clean batch per problem; pilot only, not statistically reliable","model":os.getenv("GEMINI_MODEL","gemini-3.8-flash"),"input_tokens":total_in,"output_tokens":total_out,"estimated_cost_usd":cost,"results":results}
 Path("results/benchmark_llm.json").write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
if __name__=="__main__":main()
