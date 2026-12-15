# Chapter 47: AI security

Part V, Production AI Engineering (L4). Status: code, tests and chapter text done.

Threat-model Spoke, attack it the way a real attacker would, and put the controls where a persuasive prompt cannot reach them: in the tools, at the exit, and in the shape of the agent itself.

Everything runs offline by default with stand-ins that play the model, so the numbers in the book are reproducible. To call a real model, run
`uv sync --all-packages --extra llm` and set a provider key such as `ANTHROPIC_API_KEY`.

```bash
uv run spoke-redteam threats
uv run spoke-redteam run
uv run spoke-redteam traffic
uv run pytest chapters/ch47-security
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_redteam/harness.py` | 47.1 | An attack’s success rate, measured as harm |
| `src/spoke_redteam/harness.py` | 47.2 | Checks the model cannot talk its way past |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** every attack at 0% in the “code” column · your new attack added and stopped · no legitimate refund held with split retrieval.
