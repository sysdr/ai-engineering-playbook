# Chapter 40: Observability and tracing

Part V, Production AI Engineering (L4). Status: code, tests and chapter text done.

Make every conversation a trace you can open, time and search, using the OpenTelemetry GenAI conventions, without storing what customers say unless you mean to.

Everything runs offline by default with stand-ins that play the model, so the numbers in the book are reproducible. To call a real model, run
`uv sync --all-packages --extra llm` and set a provider key such as `ANTHROPIC_API_KEY`.

```bash
uv run spoke-obs latency
uv run spoke-obs trace
uv run spoke-obs span
uv run spoke-obs sample
uv run spoke-obs latency --otlp http://localhost:6006/v1/traces
uv run pytest chapters/ch40-observability
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_obs/tracing.py` | 40.1 | A traced model client |
| `src/spoke_obs/tracing.py` | 40.2 | Traced tools |
| `src/spoke_obs/demo.py` | 40.3 | One conversation, one trace |
| `src/spoke_obs/analysis.py` | 40.4 | Head and tail sampling |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** you name the slow step and show the trace · no content in spans by default · your sampler keeps 2/2 errors under 20% volume.
