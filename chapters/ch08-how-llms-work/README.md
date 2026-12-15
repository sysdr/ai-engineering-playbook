# Chapter 8: How LLMs work

Part II, Working with LLMs (L1). Status: code, tests and chapter text done.

A language model reads tokens, mixes them with attention and picks the next one by sampling. Build each of those three pieces in NumPy on the shop’s own pages, and every API setting you meet afterward will make sense.

Everything runs offline: model calls go to simulated models through playbook.llm, so the numbers in the book are reproducible. Where a command takes --live, add it with an API key to measure real models.

```bash
uv run spoke-llm tokenize
uv run spoke-llm attention
uv run spoke-llm generate
uv run pytest chapters/ch08-how-llms-work
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_llm/tokens.py` | 8.1 | Byte-pair encoding, trained on the shop’s pages |
| `src/spoke_llm/attention.py` | 8.2 | Scaled dot-product attention with a causal mask |
| `src/spoke_llm/sample.py` | 8.3 | Greedy, temperature and top-p decoding |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** five messages tokenized with the most expensive one explained · the vocabulary experiment recorded · attention rows checked · a decoding setting chosen for customer replies, with numbers.
