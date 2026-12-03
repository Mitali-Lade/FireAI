# Rules vs LLMs — interview-focused engineering repository

A reproducible Python research project comparing deterministic rules, query-time Gemini reasoning, LLM-assisted rule compilation, statistics, and selective semantic review.

> **Status:** runnable engineering prototype. Do not represent it as a legally validated tax product or a fully completed hiring submission. The official Income Tax calculator's 30-case validation and a pinned NYC 2023 data snapshot still need to be completed by the submitter. Benchmark outputs are synthetic/local measurements, not official-source validation.

## Quick start (Python 3.10+)

```bash
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python -m pytest -q
python scripts/run_all.py
python scripts/benchmark_a.py
python scripts/benchmark_b.py
# Optional Gemini pilot for batch-level LLM detector review:
python scripts/benchmark_llm.py
```

Optional Gemini experiment:

```bash
cp .env.example .env
# Set GEMINI_API_KEY and optionally GEMINI_MODEL in .env
# benchmark_a retrieves FY-specific official-source chunks from project_a/data/law_corpus.json
python scripts/benchmark_a.py
```

The Gemini paths are optional. Rule-based tax calculation and data checks run without an API key. The RAG retriever is intentionally TF-IDF lexical retrieval for this small, auditable corpus; it is not a vector database or a substitute for source validation.

To create a one-time LLM-compiled candidate from downloaded/copied official legal text:

```bash
python scripts/compile_tax_rules.py --fy 2025-26 --source official_finance_act_extract.txt --output candidate_2025_26.json
```

The output is always `pending_human_review`. Review every parameter and source, then call `approve_rule_document(...)` from Python or build a release approval command before it can run in production. Test fixtures are explicitly marked `test_fixture` and require an opt-in flag.

## Repository map

```text
project_a/
  data/compiled_rules/       reviewed-format JSON rule fixtures for both FYs
  data/natural_language_cases.json  50 plain-language/Hinglish cases
  data/tax_cases.json               200 golden inputs with expected tax for both regimes
  data/official_reference_results_template.csv  30-case manual validation template
  tax_engine/models.py       typed input and missing-fact validation
  tax_engine/rules.py        versioned slabs and limits
  tax_engine/calculator.py   deterministic salary-only arithmetic
  tax_engine/parser.py       extracted-fact validation and questions
  tax_engine/llm.py          Gemini fact-extraction adapter
  tax_engine/implementations.py  three-way comparison adapters
  tax_engine/compiled.py    candidate compiler, approval gate, JSON execution
  tests/                    threshold, oracle, parser and compiled tests
project_b/
  downloader.py              Socrata 2023 snapshot downloader + SHA-256 manifest
  profile.py                 raw dataset profiler
  injector.py                deterministic corruption injector
  detectors/rules.py         schema, temporal, geographic, PII and semantic rules
  detectors/statistical.py   batch drift checks
  detectors/llm.py            optional semantic escalation
  detectors/hybrid.py         orchestration
  tests/                     injection and detector tests
scripts/
  run_all.py                 smoke run
  benchmark_a.py             repeatability and latency
  benchmark_b.py             synthetic batch-level detection and false-alarm rates
RESULTS_A.md / RESULTS_B.md / DECISION_MATRIX.md / AI_USAGE.md / COMPLETION_AUDIT.md
```

## Project A design

1. Parse only facts explicitly stated by the user. Unknown values remain unknown.
2. Validate extracted facts with Pydantic. HRA requires basic salary and metro status; parent 80D requires parent age category.
3. Select the financial-year-specific ruleset.
4. Calculate both regimes in deterministic Python.
5. Return line items and clause labels.
6. Compare old and new regimes; do not allow the LLM to override the tax amount.

The three experiments are:
- **Hand-coded rules:** `hand_coded()` calls the reviewed Python calculator.
- **LLM at query time:** `query_time_llm()` asks Gemini to calculate from retrieved FY-specific source chunks using the local TF-IDF lexical RAG retriever. It is a comparator, not an authoritative path.
- **LLM-compiled rules:** `compile_rule_document()` produces a candidate JSON document; `approve_rule_document()` is a separate human gate; `run_compiled()` executes the approved JSON parameters deterministically.

Compiled JSON fixtures in this repository are test fixtures generated from the current Python configuration. They are not a substitute for statutory review and sign-off.

## Project B design

NYC 311 dataset ID: `erm2-nwe9`. The downloader filters `created_date` to the half-open interval 2023-01-01 through 2024-01-01, writes CSV and a manifest containing retrieval time, row count and SHA-256. The dataset is live and changes over time; archive the exact snapshot used for submitted metrics.

The injector has separate `drop_column` and `rename_column` modes (the assignment groups these as one schema problem), plus type change, date format switch, coordinate swap, exact/near duplicates, null spike, temporal inversion, ZIP/borough mismatch, complaint/descriptor mismatch, status/resolution conflict and PII injection.

The benchmark measures **batch-level** detection and clean-batch false alarms on synthetic batches. It does not claim row-level recall or real-world prevalence. The ZIP/borough and semantic rules are intentionally conservative heuristics and require a validated reference taxonomy before production use.

## Private GitHub submission

```bash
git init
git add .
git commit -m "Build rules vs LLMs evaluation"
git branch -M main
git remote add origin <your-private-repository-url>
git push -u origin main
```

Create the repository as private and share access with the hiring team. Never commit `.env`, API keys or personal tax data.

## Reproducibility and evidence

- `python -m pytest -q` runs unit and generated tests (1,070 passed in the review environment; rerun locally).
- `benchmark_a.py` measures local p50/p95 and repeatability for rules and compiled JSON; Gemini is skipped unless configured.
- `benchmark_b.py` runs 20 seeded corruptions per problem and 20 clean batches.
- `results/` stores generated JSON outputs.
- `python scripts/submission_audit.py` checks the remaining external evidence gates; `--strict` exits non-zero while any are open.
- Cost for Gemini must use actual API usage metadata and the pricing applicable on the test date. Do not invent costs.
- Before submission, validate >=30 input cases with the official tax calculator and preserve the input/output evidence in `project_a/data/official_reference_results.csv`.

## Official source material

- Income Tax Department, Salaried Individuals AY 2025-26: https://www.incometax.gov.in/iec/foportal/help/individual/return-applicable-3
- Income Tax Department, New vs Old Regime FAQs (HRA and deduction availability): https://www.incometax.gov.in/iec/foportal/help/new-tax-vs-old-tax-regime-faqs
- Finance (No. 2) Bill 2024, standard deduction amendment: https://www.indiabudget.gov.in/budget2024-25/doc/Finance_Bill.pdf
- Finance Bill 2025, official Union Budget source: https://www.indiabudget.gov.in/budget2025-26/doc/Finance_Bill.pdf
- Gemini API model/pricing documentation: https://ai.google.dev/gemini-api/docs/pricing
- NYC Open Data dataset `erm2-nwe9`: https://data.cityofnewyork.us/Social-Services/311-Service-Requests-from-2020-to-Present/erm2-nwe9

## Important tax limitations to close before submission

The code is a salary-only research implementation. Independently verify against the Finance Act and official calculator: exact statutory rounding; surcharge and marginal relief for every threshold and regime; 87A eligibility and marginal relief; HRA salary definition and metro city list; Section 80D eligible premiums and preventive check-up treatment; 80CCD(1B) eligibility; self-occupied Section 24(b); age/residency conditions; and all excluded income types. Tax provisions and filing rules can change. This project is not tax advice.
