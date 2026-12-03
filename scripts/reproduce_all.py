"""One-command reproduction of local tests and benchmark outputs.
Use --download-data to also fetch the live NYC 2023 slice and profile it.
Official tax calculator cross-checks remain a documented manual gate.
"""
import argparse,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def run(args): subprocess.run([sys.executable,*args],cwd=ROOT,check=True)
def main():
 p=argparse.ArgumentParser();p.add_argument("--download-data",action="store_true");args=p.parse_args()
 run(["-m","pytest","-q"])
 run(["scripts/run_all.py"])
 run(["scripts/benchmark_a.py"])
 run(["scripts/benchmark_b.py"])
 data=ROOT/"project_b/data/nyc_311_2023.csv"
 if args.download_data:
  run(["-m","project_b.downloader"])
 if data.exists(): run(["-m","project_b.profile",str(data)])
 else: print("NYC raw snapshot absent; use --download-data to retrieve and profile it.")
 print("Completed local reproducibility workflow. Official 30-case tax calculator validation remains manual.")
if __name__=="__main__":main()
