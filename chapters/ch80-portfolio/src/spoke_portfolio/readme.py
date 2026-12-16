"""Write the portfolio README: three featured projects first, then everything else."""

from __future__ import annotations

from .lint import feature, lint
from .manifest import Project


def render(projects: list[Project], wanted: list[str]) -> str:
    top = feature(projects, wanted)
    lines = ["# Portfolio", "", "AI engineer. Every number below has a command that reproduces it.", ""]
    for p in top:
        lines += [f"## {p.name}", "", p.problem, "",
                  f"- **Result:** {p.number}", f"- **Reproduce:** `{p.run}`",
                  f"- **Demo:** {p.demo}", f"- **Limitation:** {p.limitation}",
                  f"- **Code:** {p.repo}", ""]
    rest = [p for p in projects if p not in top and not lint(p)]
    if rest:
        lines += ["## More", "", "| Project | Result |", "| --- | --- |"]
        lines += [f"| {p.name} | {p.number} |" for p in rest]
    return "\n".join(lines) + "\n"
