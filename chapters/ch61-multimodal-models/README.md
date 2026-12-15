# Chapter 61: Multimodal and generative media

Part VI, Models in Depth (L5). Status: code, tests and chapter text done.

Teach SpokeGPT to look. A small vision encoder turns photos of damaged wheels into tokens the language model reads like words, and the results show what a vision-language model can learn, and what its resolution hides.

Everything runs offline on one CPU core, with NumPy only, so the numbers in the book are reproducible on a laptop. No model key is needed.

```bash
uv run spoke-vision show
uv run spoke-vision compare
uv run pytest chapters/ch61-multimodal-models
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_vision/vlm.py` | 61.1 | Image tokens in front of the text |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** the table reproduced · the main confusion explained from the images · one change to the images or patches, measured.
