# Chapter 70: Strategy and economics

Part VII, Architecture and Leadership (L6). Status: code, tests and chapter text done.

Spoke saves the retailer about $430,000 a month, and the model bill is the smallest line in the sum. Build the unit-economics model that shows this, find which guesses actually move the answer, and use it to make model decisions on value rather than price.

Everything runs offline and makes no model calls. The inputs are named assumptions: change them and rerun to see which decisions move.

```bash
uv run spoke-econ
uv run spoke-econ tornado
uv run spoke-econ models
uv run pytest chapters/ch70-economics
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_econ/model.py` | 70.1 | Spoke’s monthly economics and a sensitivity check |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** the weakest input named · the break-even would-ticket share · the dear model’s break-even resolution rate · a vendor scenario compared.
