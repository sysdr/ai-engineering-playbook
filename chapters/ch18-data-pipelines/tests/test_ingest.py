import time
from dataclasses import replace
import numpy as np
from spoke_embed.corpus import load_corpus
from spoke_embed.embedders import LsaEmbedder
from spoke_store.memory import MemoryStore
from spoke_ingest.dedup import near_duplicates
from spoke_ingest.ids import chunk_id
from spoke_ingest.parse import html_to_markdown
from spoke_ingest.pipeline import CountingEmbedder, Ingestor


def setup():
    docs = load_corpus()
    emb = CountingEmbedder(LsaEmbedder().fit([d.title + d.text for d in docs]))
    return docs, emb, Ingestor(MemoryStore(64), emb)


def test_rerun_on_unchanged_corpus_makes_zero_embedding_calls():
    docs, emb, ing = setup()
    ing.sync(docs)
    before = emb.calls
    r = ing.sync(docs)
    assert emb.calls == before and len(r.unchanged) == len(docs)


def test_one_edit_reembeds_only_the_changed_section():
    docs, emb, ing = setup()
    ing.sync(docs)
    i = next(n for n, d in enumerate(docs) if d.id == "returns-policy")
    edited = replace(docs[i], text=docs[i].text.replace("$59", "$69"))
    r = ing.sync(docs[:i] + [edited] + docs[i + 1:])
    assert r.changed == ["returns-policy"] and r.chunks_embedded == 1 and r.chunks_reused >= 2


def test_delete_removes_vectors_and_acl_change_is_a_change():
    docs, emb, ing = setup()
    ing.sync(docs)
    r = ing.sync([d for d in docs if d.id != "gift-cards"])
    assert r.deleted == ["gift-cards"]
    assert all(p["doc_id"] != "gift-cards" for n, p in enumerate(ing.store.payloads) if n not in ing.store.deleted)
    i = next(n for n, d in enumerate(docs) if d.id == "rentals")
    r = ing.sync(docs[:i] + [replace(docs[i], audience="staff")] + docs[i + 1:])
    assert "rentals" in r.changed


def test_stable_chunk_ids_ignore_whitespace_and_case():
    assert chunk_id("a", "Returns", "Hello  World") == chunk_id("a", "Returns", "hello world")
    assert chunk_id("a", "Returns", "x") != chunk_id("a", "Warranty", "x")


def test_freshness_sla():
    docs, emb, ing = setup()
    ing.sync(docs)
    now = time.time()
    late = ing.freshness({"returns-policy": now + 10, "gift-cards": now - 3600}, sla_s=300, now=now + 900)
    assert late == ["returns-policy"]


def test_near_duplicates_found():
    a = "Bring your old bike to any store and get store credit toward a new one after a quick inspection by a mechanic today."
    found = near_duplicates({"x": a, "y": a.replace("today", "now"), "z": "Completely different text about tire pressure and sealant."})
    assert [(p, q) for p, q, _ in found] == [("x", "y")]


def test_html_tables_survive_parsing():
    md = html_to_markdown("<nav>menu</nav><h2>Rentals</h2><p>Daily prices.</p><table><tr><th>Bike</th><th>1 day</th></tr>"
                          "<tr><td>E-bike</td><td>$95</td></tr></table>")
    assert "## Rentals" in md and "| E-bike | $95 |" in md and "menu" not in md
