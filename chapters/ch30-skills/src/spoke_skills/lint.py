"""Check skills against the Agent Skills spec and the habits that make them load."""

from __future__ import annotations
import re
from .skills import Skill, tokens

NAME = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


# --8<-- [start:lint]
def lint(s: Skill) -> list[str]:
    out = []
    if not NAME.match(s.name) or len(s.name) > 64:
        out.append("name: lowercase letters, digits and single hyphens, max 64")
    if s.name != s.dir.name:
        out.append(f"name {s.name!r} must match its folder {s.dir.name!r}")
    if not 1 <= len(s.description) <= 1024:
        out.append("description: 1 to 1024 characters")
    if "use when" not in s.description.lower():  # (1) the trigger is the point
        out.append("description: say when to use it ('Use when ...')")
    if len(s.description.split()) < 12:
        out.append("description: too short to match real requests")
    if s.body.count("\n") > 500 or tokens(s.body) > 5000:  # (2) level-2 budget
        out.append("body: over 500 lines or 5,000 tokens; move detail to references/")
    for link in re.findall(r"\]\(([^)#]+)\)", s.body):
        if link.startswith("http"):
            continue
        if link.count("/") > 1:
            out.append(f"link {link}: keep references one level deep")
        if not (s.dir / link).is_file():  # (3) a dead link is a silent failure
            out.append(f"link {link}: file is missing")
    return out


# --8<-- [end:lint]
