"""`spoke-ingest run`: sync the help center into a store and print what changed."""

from __future__ import annotations
import argparse
from spoke_embed.corpus import load_corpus
from spoke_embed.embedders import LsaEmbedder
from spoke_store.memory import MemoryStore
from .dedup import near_duplicates
from .pipeline import CountingEmbedder, Ingestor


def main(argv=None):
    ap = argparse.ArgumentParser(prog="spoke-ingest")
    ap.add_argument("cmd", choices=["run", "dupes"])
    ap.add_argument("--manifest", default=".spoke-manifest.sqlite")
    ap.add_argument("--threshold", type=float, default=0.8)
    a = ap.parse_args(argv)
    docs = load_corpus()
    if a.cmd == "dupes":
        for x, y, j in near_duplicates({d.id: d.text for d in docs}, threshold=a.threshold):
            print(f"{j:.2f}  {x}  ~  {y}")
        return
    emb = CountingEmbedder(LsaEmbedder().fit([d.title + d.text for d in docs]))
    ing = Ingestor(MemoryStore(64), emb, a.manifest)
    r = ing.sync(docs)
    print(
        f"new {len(r.new)}  changed {len(r.changed)}  unchanged {len(r.unchanged)}  deleted {len(r.deleted)}"
    )
    print(
        f"chunks embedded {r.chunks_embedded}  reused {r.chunks_reused}  embedding calls {emb.calls}"
    )
