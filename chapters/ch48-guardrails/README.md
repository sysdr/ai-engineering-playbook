# Chapter 48: Guardrails

Part V, Production AI Engineering (L4). Status: code, tests and chapter text done.

Check what goes into Spoke and what comes out: redact card numbers without wiping out half the useful numbers, grade injection risk instead of blocking it, and catch wrong answers by comparing them with facts you already have.

Everything runs offline by default with stand-ins that play the model, so the numbers in the book are reproducible. To call a real model, run
`uv sync --all-packages --extra llm` and set a provider key such as `ANTHROPIC_API_KEY`.

```bash
uv run spoke-guards pii
uv run spoke-guards injection
uv run spoke-guards output
uv run pytest chapters/ch48-guardrails
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_guards/pii.py` | 48.1 | Card redaction with the checksum and the issuer prefixes |
| `src/spoke_guards/injection.py` | 48.2 | Pass, restrict or block |
| `src/spoke_guards/output.py` | 48.3 | Output checks against the policy and the trace |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** every valid card redacted · zero IMEIs redacted · no ordinary message blocked · your price check catches a planted wrong price.
