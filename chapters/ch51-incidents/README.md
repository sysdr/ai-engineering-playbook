# Chapter 51: Incidents and postmortems

Part V, Production AI Engineering (L4). Status: code, tests and chapter text done.

Learn from failures, Spoke’s and other people’s: measure an incident’s impact from traces, write a blameless postmortem, and turn every failure into an eval case that would have caught it, checked against the version that had the flaw.

Everything runs offline by default with stand-ins that play the model, so the numbers in the book are reproducible. To call a real model, run
`uv sync --all-packages --extra llm` and set a provider key such as `ANTHROPIC_API_KEY`.

```bash
uv run spoke-incidents impact
uv run spoke-incidents list
uv run spoke-incidents suite
uv run spoke-incidents binding
uv run pytest chapters/ch51-incidents
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_incidents/postmortem.py` | 51.1 | Incident impact, computed from traces |
| `src/spoke_incidents/candidate.py` | 51.2 | Fixes that live in code |
| `src/spoke_incidents/regression.py` | 51.3 | Deny actions nobody wrote a rule for |
| `src/spoke_incidents/regression.py` | 51.4 | Keep a case only if it reproduces the failure |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** every case in the suite reproduces its incident · the binding attack at 0% · your postmortem’s numbers each come from a command.
