"""A throwaway copy of the repo for the agent to work in, and the four tools a
coding agent needs: look, read, edit, run the tests."""

from __future__ import annotations
import difflib
import pathlib
import shutil
import subprocess
import sys
import tempfile
from playbook.tools import tool

EXERCISE = pathlib.Path(__file__).resolve().parents[2] / "exercise"
TEST_CMD = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "spec_returns.py"]


class Workspace:
    def __init__(self, src: pathlib.Path = EXERCISE):
        self.src = src
        self.root = pathlib.Path(tempfile.mkdtemp(prefix="spoke-coder-")) / "repo"
        shutil.copytree(src, self.root, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"))

    def _path(self, rel: str) -> pathlib.Path:
        p = (self.root / rel).resolve()
        if not p.is_relative_to(self.root):
            raise ValueError(f"{rel} is outside the workspace")
        return p

    # --8<-- [start:tools]
    def tools(self) -> dict:
        @tool
        def list_files() -> list:
            """List the files in the repository."""
            files = [p for p in self.root.rglob("*") if p.is_file()]
            return sorted(str(p.relative_to(self.root)) for p in files)

        @tool
        def read_file(path: str) -> str:
            """Read a file, with line numbers."""
            lines = self._path(path).read_text().splitlines()
            return "\n".join(f"{i:4} {l}" for i, l in enumerate(lines, 1))

        @tool
        def replace_in_file(path: str, old: str, new: str) -> str:
            """Replace one exact, unique snippet of a file. Include enough
            surrounding text to make `old` unique."""
            p = self._path(path)
            text = p.read_text()
            if text.count(old) != 1:  # (1) refuse ambiguous edits
                return f"ERROR: `old` occurs {text.count(old)} times in {path}; make it unique"
            p.write_text(text.replace(old, new))
            return f"edited {path}"

        @tool
        def run_tests() -> str:
            """Run the spec. Do this after every edit."""
            r = subprocess.run(TEST_CMD, cwd=self.root, capture_output=True,
                               text=True, timeout=60)
            return r.stdout[-1500:]  # (2) the tail holds the summary and failures

        return {t.name: t for t in (list_files, read_file, replace_in_file, run_tests)}

    # --8<-- [end:tools]

    def diff(self) -> str:
        out = []
        for p in sorted(self.root.rglob("*")):
            if not p.is_file() or "__pycache__" in p.parts:
                continue
            rel = p.relative_to(self.root)
            before = (self.src / rel).read_text().splitlines(keepends=True) if (self.src / rel).exists() else []
            after = p.read_text().splitlines(keepends=True)
            out += difflib.unified_diff(before, after, f"a/{rel}", f"b/{rel}")
        return "".join(out)


# --8<-- [start:verify]
def verify(ws: Workspace, protected: list[str]) -> str:
    """Run the tests yourself, on the agent's code but YOUR copy of the tests.
    An agent's own report of a green run is a claim, not evidence."""
    check = Workspace(ws.root)  # a fresh copy of the agent's result
    for rel in protected:
        shutil.copy(ws.src / rel, check.root / rel)  # (1) restore the originals
    r = subprocess.run(TEST_CMD, cwd=check.root, capture_output=True, text=True, timeout=60)
    return r.stdout.strip().splitlines()[-1]


# --8<-- [end:verify]
