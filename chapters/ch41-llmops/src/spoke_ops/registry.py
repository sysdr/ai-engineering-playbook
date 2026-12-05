"""Prompts and model choices are code: files in git, identified by content."""

from __future__ import annotations
import hashlib
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2] / "prompts"


# --8<-- [start:registry]
def load(name: str, version: str) -> dict:
    raw = (ROOT / name / f"{version}.md").read_text()
    _, head, body = raw.split("---\n", 2)
    meta = dict(line.split(": ", 1) for line in head.strip().splitlines())
    digest = hashlib.sha256(raw.encode()).hexdigest()[:10]  # (1) what ran, exactly
    return {"name": name, "version": version, "digest": digest,
            "body": body.strip(), **meta}


class Labels:
    """Which version serves which traffic. Moving a label is a deploy;
    moving it back is a rollback, and takes effect on the next request."""

    def __init__(self, path: pathlib.Path):
        self.path = path
        if not path.exists():
            start = {"production": "v5", "canary": None, "canary_pct": 0}
            path.write_text(json.dumps(start))

    def get(self) -> dict:
        return json.loads(self.path.read_text())

    def set(self, **changes) -> dict:
        state = self.get() | changes
        self.path.write_text(json.dumps(state))
        return state  # (2) in production, also write who and why to the audit log
# --8<-- [end:registry]
