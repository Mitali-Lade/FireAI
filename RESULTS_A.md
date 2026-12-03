# Project A — measured results and remaining validation

## Current reproducible status

- Automated tests: **1,071 passed** in the recorded environment (`pytest -q`). Includes 200 golden salary cases with expected tax under both regimes, >200 generated income/threshold combinations, 804 independent Decimal slab-math comparisons, 16 surcharge-threshold marginal-relief checks, model validation, RAG, compiler-gate and detector tests.
- 50 plain-language/Hinglish cases: `project_a/data/natural_language_cases.json` (tested for count and variety).
- Ten-repeat local latency/repeatability: `python scripts/benchmark_a.py` writes `results/benchmark_a.json`.
- Latest run: hand-coded p50 **0.035 ms**, p95 **0.812 ms**; compiled JSON p50 **0.108 ms**, p95 **2.544 ms**. Both were deterministic across ten identical inputs. Model/API cost is $0 per 1,000 requests for these local paths. Compiled timing includes reading JSON from disk on every call.
- Query-time Gemini was **not run** because no API key was configured. Do not invent its latency, cost or accuracy.

## Validation gaps

- **Official calculator validation: 0/30 documented cases.** Complete the manual official-calculator evidence before submission.
- Decimal oracle validates slab arithmetic, not every statutory provision or end-to-end final tax result. 1,071 passing tests do not equal 1,070 official tax cases.
- Surcharge/marginal-relief combinations, statutory rounding, deduction eligibility and the entire salary-only calculation need primary-law review and official calculator comparison.
- Compiled JSON fixture parity proves deterministic execution of the current rule configuration, not that the legal interpretation is correct.

## Comparison

| Implementation | Repeatability (10x) | p50 / p95 latency | Model/API cost per 1k | Accuracy evidence |
|---|---|---:|---:|---|
| Hand-coded rules | 10/10 identical | 0.024 / 0.118 ms | $0 | Generated tests + Decimal slab oracle; official checks pending |
| Query-time LLM | Not measured | Not measured | Not measured; Gemini free-tier usage subject to quota | Not measured |
| LLM-compiled rules | 10/10 identical | 0.085 / 0.184 ms | $0 at runtime | Test-fixture parity; legal review pending |

## Official calculator evidence protocol

Create `project_a/data/official_reference_results.csv` with columns: `case_id,fy,age,residency,gross_salary,basic_salary,hra,rent,metro,80c,80ccd_1b,80d_self,80d_parents,parents_senior,home_loan,regime,official_tax,local_tax,delta,checked_at,notes`. Manually check at least 30 cases using the Income Tax Department calculator. Include threshold and deduction edge cases. Preserve dated evidence if the hiring team permits it.

## FY 2025-26 change log

| Implementation | Change | Engineering time | Breakages / silent failure risks |
|---|---|---|---|
| Hand-coded | Added FY-specific new-regime slabs, standard deduction and 87A parameters in config | Record actual elapsed time | Wrong effective date or a stale threshold can silently produce a plausible wrong amount |
| Query-time LLM | Updated retrieved law corpus and FY query | Record actual elapsed time after Gemini run | Retrieval may select wrong FY; model may misread marginal relief or silently invent a rule |
| Compiled rules | Generate a candidate JSON ruleset, validate, human approve, run regression | Record actual elapsed time | Wrong generated values can execute deterministically unless source and golden tests catch them |

## Proposed ship design

LLM for plain-language extraction and clarifying dialogue; deterministic Python for all tax arithmetic and eligibility; versioned, human-approved rule configuration for law updates; source/clause provenance on every line item; fail closed on missing facts; official-calculator and regression gates before each release. Query-time LLM arithmetic is not authoritative.
