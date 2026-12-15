# Chapter 52: Transformer internals: build a GPT

Part VI, Models in Depth (L5). Status: code, tests and chapter text done.

Build SpokeGPT, a small GPT, from nothing: a tokenizer, a transformer, a training loop and the gradients behind it. Train it on the shop’s own help pages in under a minute on one CPU core, then take it apart to see which pieces matter.

Everything runs offline on one CPU core, with NumPy only, so the numbers in the book are reproducible on a laptop. No model key is needed.

```bash
uv run spoke-gpt tokenize "…"
uv run spoke-gpt train --out my.npz
uv run spoke-gpt sample "Free shipping"
uv run spoke-gpt attention "…" --layer 0
uv run spoke-gpt ablate
uv run pytest chapters/ch52-gpt-from-scratch
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_gpt/tokenizer.py` | 52.1 | Byte-pair encoding, trained on the help pages |
| `src/spoke_gpt/model.py` | 52.2 | A transformer block |
| `src/spoke_gpt/train.py` | 52.3 | Pretraining, with the best step kept |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** gradient checks pass · held-out loss under 3.0 · a note naming the step where your long run started to memorize · ablation rows marked “inside noise” where they are.
