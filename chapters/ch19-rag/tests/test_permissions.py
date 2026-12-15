from spoke_embed.corpus import load_corpus
from spoke_rag.cli import build

STAFF_QUESTIONS = ["fraud review threshold for big orders", "goodwill warranty exception GW-1",
                   "price match override at the register", "supplier lead time for frames"]


def test_shopper_never_retrieves_staff_documents():
    r = build()
    staff = {d.id for d in load_corpus() if d.audience == "staff"}
    for q in STAFF_QUESTIONS:
        top, trace = r.retrieve(q, ["public"], k=50)
        assert not staff & {c.doc_id for c in top}
        assert not staff & {r.chunks[int(i)].doc_id for i in trace.fused_ids}


def test_staff_can_retrieve_staff_documents():
    r = build()
    top, _ = r.retrieve("goodwill warranty exception GW-1", ["public", "staff"], k=5)
    assert top[0].doc_id == "staff-warranty-goodwill"


def test_selective_filter_still_fills_the_context():
    r = build()
    top, _ = r.retrieve("fraud review threshold for big orders", ["public"], k=5)
    assert len(top) == 5          # filtering inside the search never starves the model
