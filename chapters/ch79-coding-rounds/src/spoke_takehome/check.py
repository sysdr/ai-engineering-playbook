"""Check a take-home submission the way a reviewer skims it in five minutes."""

from __future__ import annotations

import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[2]


def section(readme: str, name: str) -> str:
    m = re.search(rf"^## {name}\n(.*?)(?=^## |\Z)", readme, re.M | re.S | re.I)
    return m.group(1).strip() if m else ""


# --8<-- [start:check]
def checks(root: pathlib.Path = ROOT) -> list[tuple[bool, str]]:
    doc = root / "SUBMISSION.md"
    readme = doc.read_text() if doc.exists() else ""
    code = "\n".join(p.read_text() for p in root.rglob("*.py"))
    n_tests = len(re.findall(r"^def test_", "\n".join(
        p.read_text() for p in (root / "tests").glob("test_*.py")), re.M))
    return [
        (bool(re.search(r"uv run|pip install|python -m", section(readme, "How to run"))),
         "write-up says how to run it in one command"),                       # (1)
        (bool(re.search(r"\d+%", section(readme, "Results"))),
         "results give measured numbers"),
        (len(section(readme, "Decisions").splitlines()) >= 2,
         "decisions explain at least two choices"),
        (bool(section(readme, "Limitations")), "limitations are stated"),     # (2)
        (bool(section(readme, "Next")), "next steps are named"),
        (n_tests >= 3, f"tests: {n_tests}"),
        (not re.search(r"sk-[A-Za-z0-9]{16,}|api_key\s*=\s*['\"]\w", code),
         "no secrets in the code"),                                          # (3)
    ]
# --8<-- [end:check]


def main(root: pathlib.Path = ROOT):
    rows = checks(root)
    for ok, what in rows:
        print(f"  [{'x' if ok else ' '}] {what}")
    print(f"{sum(ok for ok, _ in rows)} of {len(rows)} ready")
