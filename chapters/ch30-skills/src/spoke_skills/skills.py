"""Load Agent Skills the way agents do: names and descriptions up front, the
body when a task needs it, and bundled files only when the body points to them."""

from __future__ import annotations
import pathlib
import re
from dataclasses import dataclass, field

SKILLS = pathlib.Path(__file__).resolve().parents[2] / "skills"


@dataclass
class Skill:
    name: str
    description: str
    dir: pathlib.Path
    body: str
    meta: dict = field(default_factory=dict)


def parse(path: pathlib.Path) -> Skill:
    """SKILL.md = YAML frontmatter + Markdown. Flat keys plus one nested map
    (metadata) cover the spec, so we skip a YAML dependency."""
    text = path.read_text()
    m = re.match(r"---\n(.*?)\n---\n?(.*)", text, re.S)
    if not m:
        raise ValueError(f"{path}: no frontmatter")
    meta, parent = {}, None
    for line in m.group(1).splitlines():
        if not line.strip():
            continue
        key, _, val = line.strip().partition(":")
        val = val.strip().strip('"')
        if line.startswith(" ") and parent:
            meta[parent][key] = val
        elif val:
            meta[key], parent = val, None
        else:
            meta[key], parent = {}, key
    return Skill(meta.get("name", ""), meta.get("description", ""), path.parent,
                 m.group(2).strip(), meta)  # fmt: skip


def load_all(root: pathlib.Path = SKILLS) -> dict[str, Skill]:
    return {s.dir.name: s for s in map(parse, sorted(root.glob("*/SKILL.md")))}


def tokens(text: str) -> int:
    return len(text) // 4  # rough: 4 characters per token


# --8<-- [start:disclose]
def catalog(skills: dict[str, Skill]) -> str:
    """Level 1: about 50 to 100 tokens per skill, in every request."""
    lines = [f"- {s.name}: {s.description}" for s in skills.values()]
    return "Skills you can load with load_skill(name):\n" + "\n".join(lines)


def make_skill_tools(skills: dict[str, Skill]):
    from playbook.tools import tool

    @tool
    def load_skill(name: str) -> str:
        """Load a skill's full instructions. Use as soon as a listed skill
        matches the task, before calling any other tool."""
        s = skills.get(name)
        return s.body if s else f"No skill named {name!r}."  # (1) level 2

    @tool
    def read_skill_file(name: str, path: str) -> str:
        """Read a file that a loaded skill links to, such as references/x.md."""
        s = skills.get(name)
        if not s:
            return f"No skill named {name!r}."
        target = (s.dir / path).resolve()
        if not target.is_relative_to(s.dir.resolve()) or not target.is_file():
            return f"No file {path!r} in {name}."  # (2) no ../ escapes
        return target.read_text()  # (3) level 3, only when the body says so

    return {t.name: t for t in (load_skill, read_skill_file)}


# --8<-- [end:disclose]


def eager_prompt(skills: dict[str, Skill]) -> str:
    """What you would send if you pasted every procedure into the system prompt."""
    parts = []
    for s in skills.values():
        parts.append(s.body)
        parts += [p.read_text() for p in sorted(s.dir.rglob("*")) if p.is_file() and p.name != "SKILL.md"]
    return "\n\n".join(parts)
