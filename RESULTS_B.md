# Project B — measured results and remaining validation

## Dataset snapshot

Dataset: NYC Open Data `erm2-nwe9`, created-date filter 2023-01-01 inclusive to 2024-01-01 exclusive. Run `python -m project_b.downloader` from repository root. Preserve CSV and manifest. The live dataset changes; no real-data findings are claimed until this exact snapshot is profiled.

## Synthetic detector benchmark

Run `python scripts/benchmark_b.py`. Protocol: 20 seeded corruptions per problem and 20 clean batches, each 500 rows. The schema problem is tested in two variants (rename and drop), so the table has 13 rows for the assignment's 12 problem categories. Metric is **batch-level detection** (whether the batch triggered the expected alert), not row-level recall. Clean-batch FPR is the proportion of clean batches with any alert. Results are in `results/benchmark_b.json`.

| Problem / variant | Rules detection | Statistics detection | Hybrid detection | Hybrid clean-batch FPR | Hybrid p50 (ms) | Hybrid rows/sec |
|---|---:|---:|---:|---:|---:|---:|
| drop_column | 100% | 0% | 100% | 0% | 10.04 | 49793 |
| rename_column | 100% | 0% | 100% | 0% | 11.13 | 44909 |
| type_change | 100% | 0% | 100% | 0% | 20.53 | 24350 |
| date_format_switch | 0% | 100% | 100% | 0% | 19.11 | 26167 |
| lat_lon_swapped | 100% | 0% | 100% | 0% | 17.92 | 27907 |
| exact_duplicates | 100% | 0% | 100% | 0% | 18.57 | 26920 |
| near_duplicates | 100% | 0% | 100% | 0% | 19.19 | 26049 |
| null_spike | 0% | 100% | 100% | 0% | 20.52 | 24364 |
| closed_before_created | 100% | 0% | 100% | 0% | 23.40 | 21365 |
| zip_borough_mismatch | 100% | 0% | 100% | 0% | 20.95 | 23866 |
| complaint_descriptor_mismatch | 100% | 0% | 100% | 0% | 18.86 | 26514 |
| status_resolution_conflict | 100% | 0% | 100% | 0% | 20.05 | 24933 |
| pii_text | 100% | 0% | 100% | 0% | 18.72 | 26704 |

The current toy fixture produced 100% batch detection and 0% clean-batch FPR for all injected problems. This is not evidence of zero production false alarms: the synthetic fixtures are deliberately separable and the semantic rules are narrow. Throughput is measured on this runtime and 500-row in-memory batches; it is not a laptop-wide or distributed benchmark. `cost_per_million_rows_usd` in JSON is **external model/API cost only** (zero because no LLM is invoked); CPU/memory/cloud compute is not priced.

## LLM detector status

Gemini review is implemented as an optional adapter in `project_b/detectors/llm.py`, including PII redaction before sending minimized semantic candidates, but no API benchmark was run. Do not report LLM detection, cost, throughput or explanation-quality numbers until an adjudicated semantic sample has been evaluated with actual API usage metadata.

## Real-data findings

Not measured yet. Run `python -m project_b.downloader` then `python -m project_b.profile project_b/data/nyc_311_2023.csv`. Review counts and representative examples against the pinned manifest hash.

## Detector choice

- Schema/type/temporal/coordinate/duplicate/PII: rules.
- Null spike and mixed date-format drift: statistics.
- Near-duplicate candidate: similarity/rules prefilter; tune on labeled real data.
- Complaint/descriptor and status/resolution: narrow rules first, selective LLM for ambiguous cases only.
- ZIP/borough: replace starter prefix heuristic with authoritative ZIP/borough reference data before production.

## Scale design: 50M rows/day, 120 customers

Average fleet throughput is about 579 rows/second (50,000,000 / 86,400); peak load must be measured and provisioned above average. Partition by tenant and ingestion time, use vectorized/distributed rules, tenant-specific schema and baselines, batch statistics, and asynchronous selective semantic escalation. Add per-tenant budgets, rate limits, queue/backpressure, DLQs, retries, idempotency and retention controls. Do not send all rows to an LLM.
