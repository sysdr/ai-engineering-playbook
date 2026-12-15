# Chapter 14: Multimodal basics

Part II, Working with LLMs (L1). Status: code, tests and chapter text done.

Customers send screenshots and suppliers send PDFs. Get both into a model at a cost you chose on purpose: resize images with the text size in mind, and send a PDF’s text instead of its pixels whenever it has any.

Everything runs offline: model calls go to simulated models through playbook.llm, so the numbers in the book are reproducible. Where a command takes --live, add it with an API key to measure real models.

```bash
uv run spoke-see --save out/
uv run spoke-see --live
uv run pytest chapters/ch14-multimodal
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_see/images.py` | 14.1 | Resize, encode and price an image |
| `src/spoke_see/ask.py` | 14.2 | Ask one question about one screenshot |
| `src/spoke_see/docs.py` | 14.3 | Route a PDF by whether it has a text layer |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** the smallest size with 20 of 20 found · the JPEG question answered with byte counts · a written resize policy for two Spoke tasks.
