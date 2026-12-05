# Chapter 41: LLMOps and delivery

Part V, Production AI Engineering (L4). Status: code, tests and chapter text done.

Version prompts and model pins like code, gate them in CI, release them to a few customers first, and roll back by moving a label.

Everything runs offline by default with stand-ins that play the model, so the numbers in the book are reproducible. To call a real model, run
`uv sync --all-packages --extra llm` and set a provider key such as `ANTHROPIC_API_KEY`.

```bash
uv run spoke-ops show
uv run spoke-ops ci v5 v7
uv run spoke-ops ci v5 v6
uv run spoke-ops canary
uv run pytest chapters/ch41-llmops
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_ops/registry.py` | 41.1 | A prompt registry with labels |
| `ci/prompt-gate.yml` | 41.2 | The gate as a pull-request check |
| `src/spoke_ops/canary.py` | 41.3 | Guardrail checks per segment |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** the gate passes v7 and fails v6 with exit codes · the canary rolls v7 back at 5% · you can explain what the overall metric missed.
