# Chapter 56: Data for models

Part VI, Models in Depth (L5). Status: code, tests and chapter text done.

Fix the router from the data side. Generate new wording, remove the near-duplicates it creates, and keep test tickets out of training, then watch a leaked test set turn 54% into a fake 99%.

Everything runs offline on one CPU core, with NumPy only, so the numbers in the book are reproducible on a laptop. No model key is needed.

```bash
uv run spoke-modeldata show --n 10
uv run spoke-modeldata compare
uv run pytest chapters/ch56-model-data
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_modeldata/synth.py` | 56.1 | A rule-based rewriter |
| `src/spoke_modeldata/dedup.py` | 56.2 | MinHash with LSH buckets |
| `src/spoke_modeldata/contam.py` | 56.3 | N-gram decontamination |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** the table reproduced · a sample of dropped near-duplicates read · every leaked ticket caught, with which filter caught it.
