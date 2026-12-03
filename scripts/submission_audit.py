"""Check submission gates without pretending manual/external evidence exists."""
import argparse
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--strict", action="store_true",
                        help="exit non-zero when manual/external submission gates are incomplete")
    args = parser.parse_args()

    required = [
        "project_a", "project_b", "RESULTS_A.md", "RESULTS_B.md",
        "DECISION_MATRIX.md", "AI_USAGE.md", "pyproject.toml",
        "scripts/reproduce_all.py",
    ]
    missing = [item for item in required if not (ROOT / item).exists()]

    official_csv = ROOT / "project_a/data/official_reference_results.csv"
    official_count = 0
    if official_csv.exists():
        with official_csv.open(newline="", encoding="utf-8") as f:
            official_count = sum(1 for row in csv.DictReader(f) if row.get("official_tax", "").strip())

    nyc_csv = ROOT / "project_b/data/nyc_311_2023.csv"
    nyc_manifest = nyc_csv.with_suffix(".manifest.json")
    benchmark_a_path = ROOT / "results/benchmark_a.json"
    benchmark_a = {}
    if benchmark_a_path.exists():
        try:
            import json
            benchmark_a = json.loads(benchmark_a_path.read_text(encoding="utf-8"))
        except (ValueError, OSError):
            benchmark_a = {}
    query_llm = benchmark_a.get("implementations", {}).get("query_time_llm", {})
    benchmark_llm_path = ROOT / "results/benchmark_llm.json"
    gates = {
        "required_deliverables_present": not missing,
        "official_calculator_cases_at_least_30": official_count >= 30,
        "pinned_nyc_2023_snapshot_and_manifest_present": nyc_csv.exists() and nyc_manifest.exists(),
        "gemini_query_time_benchmark_completed": query_llm.get("status") != "not_run" and bool(query_llm),
        "gemini_project_b_benchmark_present": benchmark_llm_path.exists(),
    }

    print("Missing required deliverables:", missing or "none")
    print("Official calculator cases with official_tax populated:", official_count, "/ 30")
    print("Submission gates:")
    for name, passed in gates.items():
        print(f"  [{'PASS' if passed else 'OPEN'}] {name}")
    if args.strict and (missing or not all(gates.values())):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
