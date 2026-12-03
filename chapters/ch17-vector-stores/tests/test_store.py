import importlib.util
import os
import numpy as np
import pytest
from spoke_embed.embedders import normalize
from spoke_store.memory import MemoryStore
from spoke_store.compress import to_int8, to_binary, binary_search_rescored, truncate
from spoke_store.bench import clustered, filter_demo, bench


def test_post_filter_starves_and_in_index_does_not():
    r = filter_demo(n=5000, share=0.02)
    assert r["post"][0] < 2          # selective filter: post-filtering returns almost nothing
    assert r["in"][0] == 10 and r["pre"][0] == 10


def test_update_and_delete_with_tombstones():
    s = MemoryStore(4, n_lists=2)
    v = normalize(np.eye(4))
    s.upsert(["a", "b", "c", "d"], v, [{}] * 4)
    s.delete({"b"})
    assert "b" not in s.search(v[1], 4, mode="pre")
    s.upsert(["a"], v[2:3], [{"v": 2}])          # update moves "a"
    s.compact()
    assert s.ids.count("a") == 1 and len(s.ids) == 3


def test_int8_keeps_ranking():
    X = clustered(2000, 64)
    q8, scale = to_int8(X)
    q = X[0]
    exact = np.argsort(-(X @ q))[:10]
    approx = np.argsort(-((q8.astype(np.float32) @ q) * scale / 127))[:10]
    assert len(set(exact) & set(approx)) >= 9


def test_binary_with_rescore_beats_without():
    X = clustered(5000, 256)
    codes = to_binary(X)
    rec = lambda over: np.mean([len(set(binary_search_rescored(q, codes, X, 10, over)) & set(np.argsort(-(X @ q))[:10])) / 10
                                for q in clustered(20, 256, seed=9)])
    assert rec(10) > rec(1)


def test_truncate_renormalizes():
    assert np.allclose(np.linalg.norm(truncate(clustered(10, 64), 16), axis=1), 1)


def test_bench_runs_small():
    rows = bench(n=3000, dim=64, n_q=10)
    assert rows[0]["recall@10"] == 1.0 and len(rows) == 8


@pytest.mark.skipif(importlib.util.find_spec("qdrant_client") is None, reason="pip install qdrant-client")
def test_qdrant_local_mode_filters():
    from spoke_store.qdrant_store import build_qdrant, search_qdrant
    X = clustered(300, 16)
    aud = ["staff" if i % 3 else "public" for i in range(300)]
    c = build_qdrant([f"d{i}" for i in range(300)], X, [{"audience": a} for a in aud])
    hits = search_qdrant(c, X[1], 10, ["public"])
    assert len(hits) == 10 and all(int(h[1:]) % 3 == 0 for h in hits)


@pytest.mark.skipif(not os.getenv("PG_DSN"), reason="set PG_DSN to a Postgres with pgvector")
def test_pgvector_filters():
    from spoke_store.pg_store import build_pg, search_pg
    X = clustered(300, 16)
    aud = ["staff" if i % 3 else "public" for i in range(300)]
    con = build_pg(os.environ["PG_DSN"], [f"d{i}" for i in range(300)], X, [{"audience": a} for a in aud], "m1")
    hits = search_pg(con, X[1], 10, ["public"], "m1")
    assert len(hits) == 10 and all(int(h[1:]) % 3 == 0 for h in hits)
