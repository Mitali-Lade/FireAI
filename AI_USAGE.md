# AI usage note — complete honestly before submission

- Assistant used: OpenAI ChatGPT (GPT-6) for architecture discussion, code scaffolding, tests, documentation and code review.
- Tools used: Python/pytest in the local execution environment; web research for official Income Tax Department and NYC Open Data public documentation.
- Delegated: initial repository structure, test scaffolding, detector examples, benchmark harness and interview preparation material.
- Human review required: all tax-law interpretation, official calculator outputs, NYC dataset snapshot and profiling, detector thresholds, benchmark conclusions, and final GitHub publication.
- Known AI/code limitation caught during review: an initial NYC coordinate-swap heuristic would have classified valid New York City coordinates as swapped. It was narrowed to the NYC swapped-coordinate pattern and tested. This demonstrates why generated code needs adversarial fixtures.
- Another important limitation: compiled JSON test fixtures demonstrate deterministic execution, not that an LLM has correctly interpreted legislation. Human approval and official validation remain mandatory.
- Specific input-validation correction: an early model defaulted a missing taxpayer age to 30. That would silently select the wrong old-regime slab for a senior citizen. I changed age to nullable, added a clarification question, and made old-regime calculation fail closed until age is supplied.
- Specific source-review correction: an older Income Tax Department FAQ states a ₹50,000 standard deduction for both regimes, but the Finance (No. 2) Act 2024 increased the new-regime standard deduction to ₹75,000 for AY 2025-26 onwards. I corrected the RAG corpus to use the Finance Act amendment rather than relying on the stale FAQ text. This is why version/effective-date checks matter.
- Before submission, the author must run the code, understand every line, record actual Gemini errors/latency/cost, and add a real observed model failure rather than inventing one.
