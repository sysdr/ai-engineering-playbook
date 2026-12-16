# Chapter 7: Deep learning basics

Part I, Foundations (L0). Status: code, tests and chapter text done.

Build a neural network by hand that reads the handwritten digits on the workshop’s repair tags: forward pass, backward pass, training loop, and the two failures every network can have. Then see which lines PyTorch writes for you.



```bash
uv run spoke-digits train
uv run spoke-digits report
uv run pytest chapters/ch07-deep-learning
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_digits/mlp.py` | 7.1 | Initialization, forward pass and backward pass for a two-layer network |
| `src/spoke_digits/mlp.py` | 7.2 | Mini-batches, validation and early stopping |
| `src/spoke_digits/torch_mlp.py` | 7.3 | The same network and loop in PyTorch |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** 95% or more on held-out digits · two failure modes diagnosed from their curves · the most confused pair named · the Part I report all green.
