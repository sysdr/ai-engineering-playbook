# AGENTS.md

Companion code for the AI Engineering Playbook. A uv workspace: one package per chapter under `chapters/`, shared helpers in `packages/playbook/`.

## Commands

```bash
uv sync --all-packages --group dev        # once, after cloning
uv run pytest chapters/ch27-agent-patterns -q   # one chapter's tests (fast; run this while you work)
uv run pytest chapters -q                 # everything CI runs; needs no model keys
uv run spoke-agent ask "refund order 193" # the Part IV agent, offline
```

## Rules

- Tests must pass offline. Anything that calls a model goes through `playbook.llm`, and tests swap in `llm.FakeLLM` with `llm.use(...)`.
- Never edit `data/spoke/spoke.db` by hand. Change `data/spoke/make_catalog.py` and regenerate; CI checks the two agree.
- Code that appears in the book sits between `# --8<-- [start:tag]` and `# --8<-- [end:tag]`. Keep those blocks under 40 lines and do not rename a tag: the book's manuscript (kept in a separate repo) pulls listings by tag.
- `# (1)` comments inside a snippet become numbered callouts in the book. Keep them short.
- Do not add a dependency to `packages/playbook`; add it to the chapter that needs it.
- Keep a change inside one chapter folder unless the task says otherwise.

## Done means

The chapter's tests pass, `uv run pytest chapters -q` passes, and the chapter's CLI demo still prints what its README shows.
