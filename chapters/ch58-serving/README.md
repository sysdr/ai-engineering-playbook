# Chapter 58: Inference and serving

Part VI, Models in Depth (L5). Status: code, tests and chapter text done.

See what happens inside an inference server. Build a KV cache, simulate static and continuous batching under the same traffic, and quantize SpokeGPT to find out what “the same model” means after rounding.

Everything runs offline on one CPU core, with NumPy only, so the numbers in the book are reproducible on a laptop. No model key is needed.

```bash
uv run spoke-serve kv
uv run spoke-serve batching
uv run spoke-serve quantize
uv run pytest chapters/ch58-serving
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_serve/kv.py` | 58.1 | One decode step with a KV cache |
| `src/spoke_serve/batching.py` | 58.2 | Static and continuous batching |
| `src/spoke_serve/quantize.py` | 58.3 | Int8 weights, one scale per column |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** all three tables reproduced · the rate where static batching breaks, named · one prompt where int8 changes the output · a cost per thousand replies.
