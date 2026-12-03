"""AGENTS.md: which files apply to a path, and do their commands still work?"""

from __future__ import annotations
import pathlib
import re
import tomllib

ROOT = pathlib.Path(__file__).resolve().parents[4]


# --8<-- [start:chain]
def chain(path: pathlib.Path, root: pathlib.Path = ROOT) -> list[pathlib.Path]:
    """Every AGENTS.md from the repo root down to `path`. Agents read them in
    this order, so the nearest file has the last word."""
    path = path.resolve()
    here = path if path.is_dir() else path.parent
    dirs = [here, *here.parents]
    dirs = dirs[: dirs.index(root) + 1] if root in dirs else [root]
    return [d / "AGENTS.md" for d in reversed(dirs) if (d / "AGENTS.md").is_file()]


# --8<-- [end:chain]


def _scripts(root: pathlib.Path) -> set[str]:
    names = set()
    for pp in root.glob("**/pyproject.toml"):
        if ".venv" in pp.parts:
            continue
        names |= set(tomllib.loads(pp.read_text()).get("project", {}).get("scripts", {}))
    return names


# --8<-- [start:check]
def check(md: pathlib.Path, root: pathlib.Path = ROOT) -> list[str]:
    """An AGENTS.md that lies is worse than none: the agent trusts it."""
    text, out = md.read_text(), []
    if text.count("\n") > 200:
        out.append("over 200 lines: agents skim long files too")
    blocks = re.findall(r"```(?:bash|sh)\n(.*?)```", text, re.S)
    if not blocks:
        out.append("no commands: say exactly how to test")  # (1)
    scripts = _scripts(root)
    for line in "\n".join(blocks).splitlines():
        cmd = line.split("#")[0].split()
        known = {"pytest", "python", "--group"}
        if cmd[:2] == ["uv", "run"] and len(cmd) > 2 and cmd[2] not in known:
            if cmd[2] not in scripts:  # (2) a renamed script breaks silently
                out.append(f"`{cmd[2]}` is not a script in this workspace")
        for tok in cmd:
            if "/" in tok and not tok.startswith(("-", "http")) and not tok.endswith("/"):
                if not (root / tok).exists():  # (3) paths that moved
                    out.append(f"path {tok} does not exist")
    return out


# --8<-- [end:check]
