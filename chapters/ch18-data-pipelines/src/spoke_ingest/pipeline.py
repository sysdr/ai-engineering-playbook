"""Incremental ingestion: only new or changed content is parsed, chunked and embedded."""

from __future__ import annotations
import json
import sqlite3
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
import numpy as np
from spoke_embed.corpus import Doc
from spoke_store.memory import MemoryStore
from .ids import chunk_id, content_hash, sections


@dataclass
class CountingEmbedder:
    """Wraps any embedder and counts the texts it was asked to embed."""

    inner: object
    calls: int = 0
    texts: int = 0

    @property
    def fingerprint(self):
        return self.inner.fingerprint

    def embed(self, texts):
        self.calls += 1
        self.texts += len(texts)
        return self.inner.embed(texts)


@dataclass
class Report:
    new: list[str] = field(default_factory=list)
    changed: list[str] = field(default_factory=list)
    unchanged: list[str] = field(default_factory=list)
    deleted: list[str] = field(default_factory=list)
    chunks_embedded: int = 0
    chunks_reused: int = 0


class Ingestor:
    def __init__(self, store: MemoryStore, embedder, manifest: str = ":memory:"):
        self.store, self.embedder = store, embedder
        self.db = sqlite3.connect(manifest)
        self.db.executescript("""
          CREATE TABLE IF NOT EXISTS docs(id TEXT PRIMARY KEY, hash TEXT, acl TEXT, source_updated TEXT, indexed_at REAL);
          CREATE TABLE IF NOT EXISTS chunks(id TEXT PRIMARY KEY, doc_id TEXT);""")

    # --8<-- [start:sync]
    def sync(self, docs: list[Doc]) -> Report:
        rep = Report()
        known = dict(self.db.execute("SELECT id, hash FROM docs"))
        seen = set()
        for d in docs:
            seen.add(d.id)
            h = content_hash(
                d.title + d.text + d.audience
            )  # (1) ACL is part of the hash
            if known.get(d.id) == h:
                rep.unchanged.append(d.id)  # (2) nothing to do, no API call
                continue
            (rep.changed if d.id in known else rep.new).append(d.id)
            self._index_doc(d, h, rep)
        for gone in set(known) - seen:  # (3) deletes are events too
            rep.deleted.append(gone)
            self._drop_doc(gone)
        self.db.commit()
        return rep

    # --8<-- [end:sync]

    def _index_doc(self, d: Doc, h: str, rep: Report) -> None:
        parts = [
            (chunk_id(d.id, path, text), path, text)
            for path, text in sections(d.text)
        ]
        old = {
            r[0]
            for r in self.db.execute(
                "SELECT id FROM chunks WHERE doc_id = ?", (d.id,)
            )
        }
        fresh = [
            p for p in parts if p[0] not in old
        ]  # unchanged sections keep their vectors
        rep.chunks_reused += len(parts) - len(fresh)
        if fresh:
            vecs = self.embedder.embed(
                [f"{d.title} > {path}\n{text}" for _, path, text in fresh]
            )
            payload = {
                "doc_id": d.id,
                "audience": d.audience,
                "updated": d.updated,
                "model": self.embedder.fingerprint,
            }
            self.store.upsert(
                [c for c, _, _ in fresh],
                vecs,
                [dict(payload, heading=p) for _, p, _ in fresh],
            )
            rep.chunks_embedded += len(fresh)
        stale = old - {p[0] for p in parts}
        self.store.delete(stale)
        self.db.executemany(
            "DELETE FROM chunks WHERE id = ?", [(c,) for c in stale]
        )
        self.db.executemany(
            "INSERT OR IGNORE INTO chunks VALUES (?, ?)",
            [(c, d.id) for c, _, _ in parts],
        )
        self.db.execute(
            "INSERT OR REPLACE INTO docs VALUES (?,?,?,?,?)",
            (d.id, h, d.audience, d.updated, time.time()),
        )

    def _drop_doc(self, doc_id: str) -> None:
        ids = {
            r[0]
            for r in self.db.execute(
                "SELECT id FROM chunks WHERE doc_id = ?", (doc_id,)
            )
        }
        self.store.delete(ids)
        self.db.execute("DELETE FROM chunks WHERE doc_id = ?", (doc_id,))
        self.db.execute("DELETE FROM docs WHERE id = ?", (doc_id,))

    # --8<-- [start:sla]
    def freshness(
        self,
        source_changed_at: dict[str, float],
        sla_s: float,
        now: float | None = None,
    ) -> list[str]:
        """Docs whose latest edit is older than the SLA but not yet in the index."""
        now = now or time.time()
        indexed = dict(self.db.execute("SELECT id, indexed_at FROM docs"))
        return [
            d
            for d, changed in source_changed_at.items()
            if indexed.get(d, 0) < changed and now - changed > sla_s
        ]

    # --8<-- [end:sla]
