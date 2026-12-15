# Chapter 55: Preference tuning and RL: DPO, GRPO

Part VI, Models in Depth (L5). Status: code, tests and chapter text done.

Teach the router from its mistakes. Staff corrections become preference pairs for DPO, a checker becomes the reward for GRPO, and a checker that asks for the wrong thing shows you reward hacking on a model small enough to watch it happen.

Everything runs offline on one CPU core, with NumPy only, so the numbers in the book are reproducible on a laptop. No model key is needed.

```bash
uv run spoke-prefs compare
uv run spoke-prefs trace --lr 1e-4
uv run pytest chapters/ch55-preference-rl
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_prefs/dpo.py` | 55.1 | The DPO loss |
| `src/spoke_prefs/grpo.py` | 55.2 | One GRPO step |
| `src/spoke_prefs/grpo.py` | 55.3 | Two checkers |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** both tables reproduced · the step where chosen starts to fall, named · a third checker and the behavior it would reward.
