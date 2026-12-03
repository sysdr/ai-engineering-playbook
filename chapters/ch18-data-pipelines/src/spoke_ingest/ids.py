"""Content hashes and stable chunk IDs."""

from __future__ import annotations
import hashlib
import re


def norm(text: str) -> str:
    """Normalize away changes that do not change meaning: case, spacing."""
    return re.sub(r"\s+", " ", text).strip().lower()


def content_hash(text: str) -> str:
    return hashlib.sha256(norm(text).encode()).hexdigest()[:16]


# --8<-- [start:chunkid]
def chunk_id(doc_id: str, heading_path: str, text: str) -> str:
    """Same document, same place, same words -> same ID, on every run.

    Never use a counter or a random UUID: re-ingesting would mint new IDs,
    orphan your eval labels and force every chunk to be re-embedded."""
    key = f"{doc_id}\x1f{heading_path}\x1f{norm(text)}"
    return f"{doc_id}:{hashlib.sha256(key.encode()).hexdigest()[:12]}"


# --8<-- [end:chunkid]


def sections(text: str) -> list[tuple[str, str]]:
    """One chunk per heading section. Chapter 19 replaces this with a smarter chunker."""
    out, path, buf = [], [], []
    for line in text.splitlines():
        m = re.match(r"^(#{1,3}) (.+)", line)
        if m:
            if "".join(buf).strip():
                out.append((" > ".join(path), "\n".join(buf).strip()))
            level = len(m.group(1))
            path = path[: level - 1] + [m.group(2).strip()]
            buf = [line]
        else:
            buf.append(line)
    if "".join(buf).strip():
        out.append((" > ".join(path), "\n".join(buf).strip()))
    return out
