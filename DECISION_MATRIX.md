# Decision matrix

| Component/check | Choice | Current evidence | Decision rationale / next evidence |
|---|---|---|---|
| Tax natural-language extraction | Hybrid: Gemini + Pydantic | 50 labeled descriptions exist; field-level precision/recall not yet measured | LLM handles varied phrasing/Hinglish; validator rejects guesses. Measure field precision, recall and clarification rate. |
| Tax slab arithmetic | Rules | 200 golden salary cases with expected tax under both regimes + 804 independent Decimal slab comparisons + 16 surcharge threshold marginal-relief tests; official 30-case validation pending | Exact, deterministic, auditable arithmetic. |
| HRA / 80C / 80CCD(1B) / 80D / 24(b) | Rules + clarification | Dependency and cap tests; official cases pending | Statutory eligibility and caps must not be inferred. Ask for missing facts. |
| FY selection | Versioned rules/config | Separate FY 2024-25 and FY 2025-26 configs and regression tests | Historical calculations must remain reproducible. |
| Query-time LLM tax calculation | LLM experiment only | Not run; Gemini API key not configured | Compare 10 repeated calls, rupee delta, latency, tokens and dated cost. Never authoritative in final architecture. |
| LLM-compiled rules | Hybrid: LLM proposal + human approval + Python execution | Compiler approval-gate test; compiled fixture matches Python rules | Model cannot self-approve. Human-reviewed JSON is deterministic at runtime. Legal validation remains pending. |
| Required columns / dtypes | Rules | Synthetic injection benchmark | Exact schema invariants; run on every batch. |
| Date format drift | Statistics + parse rules | Synthetic mixed-format batch test | Detect batch-level format mixture and parse failures. |
| Coordinate swap | Rules | Synthetic NYC coordinate-swap test | Cheap deterministic range/geography invariant. |
| Exact duplicates | Rules | Duplicate-key injection test | Stable request key or row hash. |
| Near-duplicates | Similarity/rules prefilter | Synthetic candidate test; threshold calibration on real labels pending | Fuzzy matching is not crisp equality; avoid unreviewed deletion. |
| Agency null spike | Statistics | Per-agency null-rate baseline injection test | Context-specific baselines reduce static-threshold false alarms. |
| Closed before created | Rules | Temporal inversion test | Exact invariant. |
| ZIP / borough mismatch | Rules + reference data | Starter prefix heuristic catches injected example; authoritative crosswalk pending | Replace heuristic with a validated ZIP/borough reference table. |
| Complaint / descriptor | Hybrid | Narrow known-pair injection test; semantic benchmark pending | Use known taxonomy mappings first; LLM only for ambiguous candidates. |
| Status / resolution contradiction | Hybrid | Narrow contradiction injection test; semantic benchmark pending | Free-text meaning may require context. |
| PII in free text | Rules/DLP | Synthetic email, phone and name-pattern tests; NER coverage pending | Detect/redact before any external LLM call. |
| Alert explanation | Rule template + optional LLM phrasing | Explanation faithfulness audit pending | Preserve exact evidence and rule ID; LLM may phrase but not invent root cause. |
