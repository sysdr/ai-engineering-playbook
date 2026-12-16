# Chapter 30: Agent Skills and AGENTS.md

Part IV, Agents and Agentic Systems (L3). Status: code, tests and chapter text done.

Write procedures down once, as files an agent loads only when it needs them, and give coding agents a short, true briefing about your repository.

Everything runs offline by default with stand-ins that play the model. Steps that call a real model say so; for those, run
`uv sync --all-packages --extra llm` and set a provider key such as `ANTHROPIC_API_KEY`.

```bash
uv run spoke-skills ask "I want a refund for order 193"
uv run spoke-skills lint
uv run spoke-skills tokens
uv run spoke-skills agentsmd chapters/ch30-skills
uv run pytest chapters/ch30-skills
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_skills/skills.py` | 30.1 | Three levels of loading |
| `skills/refund-request/SKILL.md` | 30.2 | skills/refund-request/SKILL.md |
| `src/spoke_skills/lint.py` | 30.3 | Lint a skill before an agent has to use it |
| `../AGENTS.md` | 30.4 | This book’s own AGENTS.md |
| `src/spoke_skills/agentsmd.py` | 30.5 | Check that AGENTS.md still tells the truth |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** large refund handed off, small one refunded · all four skills lint clean · your fifth skill loads on a matching request · the broken AGENTS.md command is caught.
