"""The same store in Postgres with pgvector. Needs a running Postgres (see the README)."""

from __future__ import annotations
import numpy as np

# --8<-- [start:pg]
SCHEMA = """
CREATE EXTENSION IF NOT EXISTS vector;
CREATE TABLE IF NOT EXISTS chunks (
  id         text PRIMARY KEY,
  doc_id     text NOT NULL,
  audience   text NOT NULL,              -- copied from the source document's ACL
  model      text NOT NULL,              -- embedding fingerprint
  embedding  vector(%(dim)s) NOT NULL
);
CREATE INDEX IF NOT EXISTS chunks_hnsw ON chunks
  USING hnsw (embedding vector_cosine_ops) WITH (m = 16, ef_construction = 64);
CREATE INDEX IF NOT EXISTS chunks_audience ON chunks (audience);
"""

SETTINGS = [
    "SET LOCAL hnsw.ef_search = 100",  # (1) wider search, better recall
    "SET LOCAL hnsw.iterative_scan = relaxed_order",  # (2) keep scanning until LIMIT rows pass
]
QUERY = """
SELECT doc_id FROM chunks
WHERE audience = ANY(%(aud)s) AND model = %(model)s
ORDER BY embedding <=> %(q)s                          -- <=> is cosine distance
LIMIT %(k)s
"""
# --8<-- [end:pg]


def build_pg(dsn: str, ids, vecs: np.ndarray, payloads, model: str):
    import psycopg
    from pgvector.psycopg import register_vector

    con = psycopg.connect(dsn, autocommit=True)
    con.execute("CREATE EXTENSION IF NOT EXISTS vector")
    register_vector(con)
    con.execute("DROP TABLE IF EXISTS chunks")
    con.execute(SCHEMA % {"dim": vecs.shape[1]})
    with con.cursor() as cur:
        cur.executemany(
            "INSERT INTO chunks VALUES (%s,%s,%s,%s,%s)",
            [
                (f"{i}#{n}", i, p["audience"], model, v)
                for n, (i, v, p) in enumerate(zip(ids, vecs, payloads))
            ],
        )
    return con


def search_pg(con, q: np.ndarray, k: int, audience: list[str], model: str):
    with con.transaction(), con.cursor() as cur:
        version = cur.execute(
            "SELECT extversion FROM pg_extension WHERE extname = 'vector'"
        ).fetchone()[0]
        for stmt in SETTINGS:
            if "iterative_scan" in stmt and tuple(
                map(int, version.split(".")[:2])
            ) < (0, 8):
                continue  # iterative scans arrived in pgvector 0.8
            cur.execute(stmt)
        cur.execute(QUERY, {"aud": audience, "model": model, "q": q, "k": k})
        return [r[0] for r in cur.fetchall()]
