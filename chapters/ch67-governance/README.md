# Chapter 67: Regulation and governance

Part VII, Architecture and Leadership (L6). Status: code, tests and chapter text done.

The retailer runs eleven AI systems. One is banned, two are high-risk and three must tell people they are dealing with an AI. Classify each system under the EU AI Act, keep a risk register that shows what nobody owns, and learn which questions belong to engineers and which to lawyers.

Everything runs offline and makes no model calls. The inputs are named assumptions: change them and rerun to see which decisions move.

```bash
uv run spoke-govern
uv run spoke-govern duties bike-finance
uv run spoke-govern register
uv run pytest chapters/ch67-governance
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_govern/classify.py` | 67.1 | A first-pass classifier, from what a system does |
| `src/spoke_govern/register.py` | 67.2 | Finding gaps in the risk register |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** each classification checked against its article · three gaps closed with a named owner and control · a new system caught by the check · all tests pass.
