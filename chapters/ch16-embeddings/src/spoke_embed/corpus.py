"""Load the Spoke & Chain help center and catalog as documents."""

from __future__ import annotations
import json
import pathlib
from dataclasses import dataclass, field
from playbook.data import spoke_data


@dataclass
class Doc:
    id: str
    title: str
    text: str
    section: str = ""
    audience: str = "public"
    updated: str = ""
    meta: dict = field(default_factory=dict)


def parse_markdown(raw: str) -> tuple[dict, str]:
    """Split `---` front matter from the body."""
    if not raw.startswith("---"):
        return {}, raw
    head, body = raw[3:].split("\n---", 1)
    fm = {}
    for line in head.strip().splitlines():
        k, _, v = line.partition(":")
        fm[k.strip()] = v.strip()
    return fm, body.lstrip("\n")


def load_corpus(
    root: pathlib.Path | None = None, folders=("help", "products")
) -> list[Doc]:
    root = root or spoke_data()
    docs = []
    for folder in folders:
        for p in sorted((root / folder).glob("*.md")):
            fm, body = parse_markdown(p.read_text())
            docs.append(
                Doc(
                    fm["id"],
                    fm["title"],
                    body,
                    fm.get("section", ""),
                    fm.get("audience", "public"),
                    fm.get("updated", ""),
                )
            )
    return docs


def load_questions(
    root: pathlib.Path | None = None, in_scope_only: bool = True
) -> list[dict]:
    root = root or spoke_data()
    qs = [
        json.loads(l)
        for l in (root / "evals/questions.jsonl").read_text().splitlines()
        if l.strip()
    ]
    return [q for q in qs if q["gold"]] if in_scope_only else qs
