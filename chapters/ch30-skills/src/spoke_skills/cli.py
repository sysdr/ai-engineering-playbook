"""`spoke-skills lint|tokens|ask|agentsmd`: skills and AGENTS.md, offline by default."""

from __future__ import annotations
import argparse
import pathlib
from contextlib import nullcontext
from playbook import llm
from .skills import catalog, eager_prompt, load_all, tokens


def main(argv=None):
    ap = argparse.ArgumentParser(prog="spoke-skills")
    ap.add_argument("cmd", choices=["lint", "tokens", "ask", "agentsmd"])
    ap.add_argument("arg", nargs="?")
    ap.add_argument("--customer", type=int, default=86)
    ap.add_argument("--no-skills", action="store_true", help="run the Chapter 27 agent instead")
    ap.add_argument("--live", action="store_true", help="use a real model")
    a = ap.parse_args(argv)
    skills = load_all()
    if a.cmd == "lint":
        from .lint import lint

        bad = 0
        for name, s in skills.items():
            issues = lint(s)
            bad += bool(issues)
            print(f"{name:18} {'ok' if not issues else str(len(issues)) + ' issues'}")
            for i in issues:
                print(f"    - {i}")
        return 1 if bad else 0
    if a.cmd == "tokens":
        n = len(skills)
        print(f"{n} skills, every request pays for:")
        print(f"  everything in the system prompt  ~{tokens(eager_prompt(skills)):>5} tokens")
        print(f"  catalog only (level 1)           ~{tokens(catalog(skills)):>5} tokens")
        for name, s in skills.items():
            print(f"    + {name:16} body when loaded  ~{tokens(s.body):>4}")
        return 0
    if a.cmd == "agentsmd":
        from .agentsmd import ROOT, chain, check

        target = pathlib.Path(a.arg or ".").resolve()
        for md in chain(target):
            issues = check(md)
            print(f"{md.relative_to(ROOT)}: {'ok' if not issues else '; '.join(issues)}")
        return 0
    from spoke_agents.loop import run_agent, show
    from spoke_agents.standin import agent_standin
    from .agent import build, skills_standin

    session, tools, system = build(a.customer, skills={} if a.no_skills else None)
    fake = agent_standin if a.no_skills else skills_standin
    with nullcontext() if a.live else llm.use(llm.FakeLLM(fake)):
        print(show(run_agent(a.arg, tools, system=system)))
