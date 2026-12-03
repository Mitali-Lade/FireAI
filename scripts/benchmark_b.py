"""Synthetic batch-level sensitivity/FPR and throughput benchmark (not row-level recall)."""
import json,time,statistics,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import pandas as pd
from project_b.injector import inject
from project_b.detectors.rules import detect
from project_b.detectors.statistical import detect_batch_anomalies
from project_b.detectors.hybrid import run

PROBLEMS={"drop_column":"schema_missing_or_renamed","rename_column":"schema_missing_or_renamed","type_change":"type_change","date_format_switch":"date_format_switch","lat_lon_swapped":"coordinate_range_or_swap","exact_duplicates":"exact_or_key_duplicate","near_duplicates":"near_duplicate_candidate","null_spike":"null_rate_drift","closed_before_created":"closed_before_created","zip_borough_mismatch":"zip_borough_mismatch_candidate","complaint_descriptor_mismatch":"complaint_descriptor_mismatch","status_resolution_conflict":"status_resolution_conflict","pii_text":"possible_pii"}
def clean_batch(n=500):
 return pd.DataFrame([{"unique_key":str(i),"created_date":f"2023-01-{(i%28)+1:02d} 10:00:00","closed_date":f"2023-01-{(i%28)+2:02d} 10:00:00","agency":"NYPD","complaint_type":"Noise - Residential","descriptor":f"Loud Music/Party {i}","status":"Closed","resolution_description":"Resolved by responding agency","borough":"BROOKLYN","incident_zip":"11201","latitude":40.7+(i%20)*.001,"longitude":-73.9} for i in range(n)])
def main():
 base=clean_batch(); baseline={"null_rates":{"descriptor":0.0}}
 output={"protocol":"20 seeded corruptions/problem; 20 clean batches; batch-level metrics on synthetic data; not row-level recall","rows_per_batch":len(base),"problems":{}}
 for problem,check in PROBLEMS.items():
  hits={"rules":0,"statistics":0,"hybrid":0};times={"rules":[],"statistics":[],"hybrid":[]}
  for seed in range(20):
   rate=.25 if problem=="null_spike" else .05
   corrupted=inject(base,problem,rate,seed)
   t=time.perf_counter();ra=detect(corrupted);times["rules"].append(time.perf_counter()-t)
   t=time.perf_counter();sa=detect_batch_anomalies(corrupted,baseline);times["statistics"].append(time.perf_counter()-t)
   t=time.perf_counter();hy=run(corrupted,baseline);times["hybrid"].append(time.perf_counter()-t)
   ha=hy["rule_alerts"]+hy["statistical_alerts"]
   if check in {a["check"] for a in ra}:hits["rules"]+=1
   if check in {a["check"] for a in sa}:hits["statistics"]+=1
   if check in {a["check"] for a in ha}:hits["hybrid"]+=1
  fpr={"rules":0,"statistics":0,"hybrid":0}
  for seed in range(20):
   clean=clean_batch()
   ra=detect(clean);sa=detect_batch_anomalies(clean,baseline);hy=run(clean,baseline);ha=hy["rule_alerts"]+hy["statistical_alerts"]
   if ra:fpr["rules"]+=1
   if sa:fpr["statistics"]+=1
   if ha:fpr["hybrid"]+=1
  family={}
  for family_name in hits:
   ms=statistics.median(times[family_name])*1000
   family[family_name]={"batch_detection_rate":hits[family_name]/20,"clean_batch_false_alarm_rate":fpr[family_name]/20,
     "p50_ms":round(ms,3),"rows_per_second":round(len(base)/(ms/1000),1) if ms else None,"cost_per_million_rows_usd":0.0}
  output["problems"][problem]=family
 output["llm_detector"]="Not benchmarked: no Gemini API calls. Implement/measure on adjudicated semantic candidates before reporting."
 Path("results/benchmark_b.json").write_text(json.dumps(output,indent=2));print(json.dumps(output,indent=2))
if __name__=="__main__":main()
