# Chapter 4: The math you actually need

Part I, Foundations (L0). Status: code, tests and chapter text done.

Four ideas carry almost all of modern AI: text as vectors, similarity as an angle, scores as probabilities, and learning as walking downhill. Build each one in a few lines of NumPy on Spoke & Chain’s own data.



```bash
uv run spoke-math search "..."
uv run spoke-math softmax
uv run spoke-math fit
uv run pytest chapters/ch04-math
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_math/vectors.py` | 4.1 | Text as word counts, compared by cosine similarity |
| `src/spoke_math/softmax.py` | 4.2 | Softmax with temperature, and entropy |
| `src/spoke_math/descent.py` | 4.3 | Gradient descent on spend versus orders |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** a search failure found and explained · one softmax value checked by hand · the largest stable learning rate found · the effect of removing scaling described with numbers.
