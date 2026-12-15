# Chapter 62: On-device and edge AI

Part VI, Models in Depth (L5). Status: code, tests and chapter text done.

Run the distilled router in the customer’s browser. Quantize it, ship it as 35 KB, rewrite the forward pass in JavaScript, and prove the browser gives the same answer as Python on every test ticket.

Everything runs offline on one CPU core, with NumPy only, so the numbers in the book are reproducible on a laptop. No model key is needed.

```bash
uv run spoke-edge export
uv run spoke-edge check
uv run pytest chapters/ch62-edge
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_edge/export.py` | 62.1 | Exporting the student for the browser |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** 100% parity · the page routing tickets as you type · the number of routes one tokenizer change breaks.
