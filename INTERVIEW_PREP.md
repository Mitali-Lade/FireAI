# 60-minute defence interview preparation

## 90-second opening

"I treated this as a decision-quality exercise, not an LLM demo. For tax, the LLM extracts explicit facts and asks clarifying questions, while a versioned deterministic engine calculates tax. I implemented the three requested paths so we can compare hand-coded rules, query-time Gemini and human-approved compiled rules. For 311, I use schema and invariant checks on every row, statistics at batch level, and selective semantic review only where free text makes deterministic rules insufficient. I separate synthetic detector performance from findings on the pinned real dataset, and I do not claim official tax accuracy until the 30 calculator checks are complete."

## Likely questions and answer frameworks

### Why not let Gemini calculate tax?
Tax amounts require repeatable statutory arithmetic. An LLM can extract user facts and explain line items, but a hallucinated deduction or wrong slab can silently change the liability. The deterministic engine is the source of truth.

### Why RAG?
RAG is useful for retrieving the correct FY-specific official provision and attaching provenance. It does not itself guarantee legal interpretation or arithmetic. Retrieved law should compile into reviewed parameters and tests.

### How do you avoid missing-fact guesses?
Unknowns remain null. Pydantic validation and dependency checks identify missing facts. Age is required to compare both regimes because the old-regime slab depends on age; HRA needs salary components and metro status only when rent is paid; 80D needs the relevant insured-person age category. Ask instead of inferring CTC percentages or city status.

### What does compiled rules mean?
A model proposes structured parameters with citations. A human reviews and approves the candidate. Runtime loads approved JSON into typed rule objects and executes Python. The model cannot self-approve.

### What is a silent failure?
A wrong result returned without an exception: e.g. the wrong FY rules loaded, a slab threshold off by one rupee, or an LLM citing a valid clause that does not apply. Prevent with FY tags, rule hashes, golden cases, boundary tests and official comparisons.

### Why use statistics for null spikes?
The expected null rate varies by agency, column and time. A per-agency baseline detects changes that a global static threshold misses. Evaluate with clean and corrupted batches to tune false alarms.

### Why not use LLM for ZIP/borough or dates?
Dates and geographic crosswalks are structured facts. Parse dates and validate coordinates/ZIP mappings deterministically against authoritative reference data. LLMs are expensive and less auditable here.

### How do you measure detector quality?
Define a labeled clean/corrupt dataset. Report TP, FP, FN, TN; recall = TP/(TP+FN), false-positive rate = FP/(FP+TN), precision = TP/(TP+FP). For this starter harness the reported metric is batch-level detection, not row-level recall. State that limitation explicitly.

### 50M rows/day — what changes?
Use distributed/vectorized rules, partition by tenant, batch-level statistics, tenant schema registry, queue/backpressure and selective asynchronous LLM escalation. Fleet average is about 579 rows/sec; size for peaks and measure actual throughput. Never send every row to Gemini.

### What if Gemini is down?
Structured-input tax calculations and all deterministic data checks continue. Natural-language ingestion can fall back to a form or deterministic parser; semantic LLM review is queued or skipped with an explicit degraded status.

## Live-coding drills

1. Add a tax slab without changing historical FYs.
2. Add a test at threshold-1, threshold and threshold+1.
3. Add a required input dependency and clarification question.
4. Add a new data-quality invariant with clean and corrupted fixtures.
5. Change a global null baseline to an agency-specific baseline.
6. Add an LLM budget cap and deterministic fallback.

## Interview discipline

- State assumptions before coding.
- Ask whether the interviewer wants row-level or batch-level metrics.
- Add a failing test first.
- Make the smallest change.
- Run targeted tests, then the full suite.
- Explain trade-offs and what evidence is still missing.
