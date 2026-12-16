# Chapter 6: Classical machine learning

Part I, Foundations (L0). Status: code, tests and chapter text done.

Train a model that predicts which club members are about to lapse, score it on customers from six months later, catch a leak that makes it look brilliant, and choose the decision threshold by money instead of by habit.



```bash
uv run spoke-churn run
uv run pytest chapters/ch06-classical-ml
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_churn/model.py` | 6.1 | Three models behind one interface |
| `src/spoke_churn/model.py` | 6.2 | A scorecard that cannot be gamed by predicting the common class |
| `src/spoke_churn/model.py` | 6.3 | Picking the threshold that earns the most |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** every row explained · the threshold recomputed for a $40 voucher · the strongest driver named · the random-split inflation measured.
