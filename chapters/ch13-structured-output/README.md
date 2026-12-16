# Chapter 13: Structured outputs and tool calling

Part II, Working with LLMs (L1). Status: code, tests and chapter text done.

Code cannot read a paragraph. Make the model return JSON that matches a schema, check what the schema cannot, and repair or quarantine the rest. Then turn it around: let the model call your code, and watch Chapter 9’s hardest task become easy.

Everything runs offline: model calls go to simulated models through playbook.llm, so the numbers in the book are reproducible. Where a command takes --live, add it with an API key to measure real models.

```bash
uv run spoke-extract
uv run pytest chapters/ch13-structured-output
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_extract/schema.py` | 13.1 | The invoice schema |
| `src/spoke_extract/schema.py` | 13.2 | Checks the schema cannot express |
| `src/spoke_extract/extract.py` | 13.3 | Extract, validate, check, and repair with feedback |
| `src/spoke_extract/refund.py` | 13.4 | The refund tool, described for the model |
| `src/spoke_extract/refund.py` | 13.5 | The policy, in code |
| `src/spoke_extract/refund.py` | 13.6 | The tool-call loop |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** the wrong-but-accepted rows explained · a decision on the quarantined invoice · the new check and tool with passing tests.
