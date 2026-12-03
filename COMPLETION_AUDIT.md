# Completion audit against the take-home PDF

Reviewed against the five-page `Rules vs LLMs Take-Home Assignment` supplied with this repository. This is an engineering-status audit, not a claim of legal or production certification.

## Executive result

**The repository is a substantial runnable prototype, but it is not yet a fully evidenced submission.** The test suite passes in the review environment (`1,071 passed`). The biggest remaining gaps are external validation and evidence: 30 official tax-calculator comparisons, a pinned/profiled NYC 2023 snapshot, and actual Gemini benchmarks. These cannot honestly be fabricated in code or documentation.

## Project A — income-tax engine

| PDF requirement | Status | Evidence / gap |
|---|---|---|
| 200+ test cases, both regimes | Implemented | `project_a/data/tax_cases.json`; golden test checks both regimes. |
| Edge cases around thresholds | Implemented, with legal review still needed | Tax validation tests include rebate/surcharge and rounding boundaries. |
| 30 official calculator comparisons | **Open** | Template exists; `project_a/data/official_reference_results.csv` with 30 completed official results is absent. |
| 50 natural-language examples, Hinglish/incomplete/contradictory | Implemented as a dataset | `natural_language_cases.json`; parser tests validate the dataset, but field-level extraction precision/recall is not benchmarked. |
| Hand-coded rules | Implemented | `hand_coded()` and versioned rule sets. |
| Query-time LLM calculation | Implemented, **not measured** | Gemini comparator exists; API key/model execution and measured output evidence are absent. |
| LLM-compiled rules | Partially implemented | Candidate generation, structural validation, human approval gate and deterministic execution exist. Checked-in JSONs are test fixtures, not independently verified LLM-generated legal rules. |
| Natural-language input and clarification | Partially implemented | Gemini extraction adapter, Pydantic validation and clarification helpers exist; an end-to-end service orchestration and measured extraction quality remain to be demonstrated. |
| Repeatability, latency, cost | Partially measured | Local deterministic paths have repeatability/latency; Gemini accuracy, latency and cost remain unmeasured. |
| Clause-level rupee traceability | Partial | Results include rule labels, slab details and source URLs; exact statutory clause mapping for every rupee/line item needs stronger evidence. |
| FY 2025–26 change | Implemented in configuration; change study incomplete | Separate FY rules and tests exist. Actual elapsed engineering time and observed breakages/silent failures are not recorded. |
| Final design | Present | `RESULTS_A.md`; proposed architecture is sensible but not fully backed by all required measurements. |

## Project B — NYC 311 data quality

| PDF requirement | Status | Evidence / gap |
|---|---|---|
| Profile real 2023 data with counts/examples | **Open** | Downloader and profiler exist, but the archive has no downloaded 2023 CSV/manifest or measured real-data profile. |
| Inject all 12 corruption categories | Implemented | `injector.py`; schema rename/drop are represented as two variants. |
| Rules/schema detector family | Implemented, heuristic coverage | `detectors/rules.py`; semantic and ZIP checks are deliberately narrow candidates. |
| Statistical/ML detector family | Partial | Batch null-rate, category-rate and date-format drift checks exist. Many categories naturally yield zero statistical detections; no trained ML model is included. |
| LLM review family | Implemented as optional adapter, **not adequately benchmarked** | Gemini batch reviewer exists. PII is intentionally excluded from external LLM review for privacy. No statistically meaningful Gemini benchmark is in the archive. |
| Per-problem detection and false-alarm metrics | Partial | Synthetic rules/statistics/hybrid batch-level benchmark exists. It is not row-level recall and does not include a measured LLM family. |
| Cost per million rows and laptop throughput | Partial | Local CPU throughput and external model/API cost placeholder are reported; actual laptop characterization and Gemini costs are absent. |
| Hybrid pipeline | Partial | Rules + statistics orchestration exists; LLM callback is optional and not wired into a benchmarked default production flow. |
| 50M/day, 120-customer scale design | Present as a design projection | `RESULTS_B.md`; no distributed load test was run. |

## Deliverables and engineering

- `project_a/`, `project_b/`, `RESULTS_A.md`, `RESULTS_B.md`, `DECISION_MATRIX.md`, and `AI_USAGE.md` are present.
- `scripts/reproduce_all.py` reproduces tests, smoke runs and local synthetic benchmarks. It explicitly cannot reproduce manual official-calculator checks or a live NYC snapshot unless downloaded.
- Packaging metadata has been made explicit for setuptools so editable installation does not fail on multiple top-level folders.
- `scripts/submission_audit.py` checks whether the external evidence gates have been completed. Run `python scripts/submission_audit.py`; use `--strict` to fail if any gate remains open.

## Before submitting

1. Complete at least 30 official Income Tax Department calculator comparisons and save the actual inputs/outputs in `project_a/data/official_reference_results.csv`.
2. Download the 2023 NYC 311 slice, retain the CSV and its SHA-256 manifest, run the profiler, inspect candidate examples, and update `RESULTS_B.md` with observed findings.
3. Run the Gemini query-time and detector experiments with the chosen model; preserve actual token usage, latency, errors, outputs and pricing assumptions. Do not fill in estimates as if they were observed.
4. Record the actual time taken for the FY 2025–26 migration and document observed failures.
5. Re-run `python scripts/reproduce_all.py` and `python scripts/submission_audit.py --strict` after the evidence is added.

**Do not submit the current benchmark tables as proof of official tax accuracy or real NYC prevalence.** They are prototype-level synthetic/local measurements and are labelled that way in the results files.
