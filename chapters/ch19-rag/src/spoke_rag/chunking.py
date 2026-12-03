"""Structure-aware chunking for Markdown help articles."""
from dataclasses import dataclass, field
import re

@dataclass
class Chunk:
    text: str
    doc_id: str
    heading: str                      # nearest section heading
    meta: dict = field(default_factory=dict)

    @property
    def id(self) -> str:              # stable across runs (Chapter 18)
        from spoke_ingest.ids import chunk_id
        return chunk_id(self.doc_id, self.heading, self.text)

# --8<-- [start:chunk]
HEADING = re.compile(r"^#{1,3} ", re.M)

def chunk_markdown(doc_id: str, text: str, max_words: int = 220,
                   overlap: int = 40) -> list[Chunk]:
    """Split on headings first, then on paragraphs, never inside a table."""
    chunks: list[Chunk] = []
    for section in _sections(text):                          # (1)
        heading = section.splitlines()[0].lstrip("# ").strip()
        blocks = re.split(r"\n\s*\n", section)               # (2)
        buf: list[str] = []
        for block in blocks:
            words = sum(len(b.split()) for b in buf)
            if buf and words + len(block.split()) > max_words:
                chunks.append(Chunk("\n\n".join(buf), doc_id, heading))
                buf = _tail(buf, overlap)                    # (3)
            buf.append(block)                                # tables stay whole
        if buf:
            chunks.append(Chunk("\n\n".join(buf), doc_id, heading))
    return chunks
# --8<-- [end:chunk]

def _sections(text: str) -> list[str]:
    starts = [m.start() for m in HEADING.finditer(text)] or [0]
    if starts[0] != 0:
        starts.insert(0, 0)
    ends = starts[1:] + [len(text)]
    return [text[s:e].strip() for s, e in zip(starts, ends) if text[s:e].strip()]

def _tail(blocks: list[str], overlap: int) -> list[str]:
    """Keep the last paragraph(s) up to `overlap` words as shared context."""
    kept, n = [], 0
    for b in reversed(blocks):
        n += len(b.split())
        if n > overlap:
            break
        kept.insert(0, b)
    return kept


def chunk_fixed(doc_id: str, text: str, size: int = 60, overlap: int = 10) -> list[Chunk]:
    """The baseline: every `size` words, wherever that lands."""
    words = text.split()
    step = size - overlap
    return [Chunk(" ".join(words[i:i + size]), doc_id, "") for i in range(0, max(1, len(words) - overlap), step)]


def with_address(title: str, c: Chunk) -> str:
    """The text we embed and index: the chunk plus where it lives."""
    return f"{title} > {c.heading}\n{c.text}" if c.heading else f"{title}\n{c.text}"
