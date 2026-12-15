# Chapter 53: Fine-tuning: SFT, LoRA, QLoRA

Part VI, Models in Depth (L5). Status: code, tests and chapter text done.

Turn SpokeGPT into Spoke’s ticket router four ways, full fine-tuning, LoRA on two matrices, LoRA on all of them, and QLoRA on 4-bit weights, and measure each on accuracy, on wording it never saw, on file size, and on what the model forgot.

Everything runs offline on one CPU core, with NumPy only, so the numbers in the book are reproducible on a laptop. No model key is needed.

```bash
uv run spoke-tune examples --split test
uv run spoke-tune compare
uv run spoke-tune route "…"
uv run spoke-tune compare --steps 120
uv run pytest chapters/ch53-fine-tuning
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_tune/sft.py` | 53.1 | Supervised fine-tuning |
| `src/spoke_tune/lora.py` | 53.2 | Attach LoRA adapters |
| `src/spoke_tune/quant.py` | 53.3 | 4-bit weights in groups of 32 |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** a row for every method with both accuracies, size and help loss · your choice of method in one sentence that cites new-wording accuracy · five of your own tickets routed and the failures noted.
