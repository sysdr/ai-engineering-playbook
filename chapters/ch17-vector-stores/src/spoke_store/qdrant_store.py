"""The same store in Qdrant. `QdrantClient(":memory:")` runs it in-process, no server."""

from __future__ import annotations
import numpy as np


# --8<-- [start:qdrant]
def build_qdrant(
    ids, vecs: np.ndarray, payloads, url: str = ":memory:", name: str = "help"
):
    from qdrant_client import QdrantClient, models

    client = QdrantClient(url) if url != ":memory:" else QdrantClient(":memory:")
    if client.collection_exists(name):
        client.delete_collection(name)
    client.create_collection(
        name,
        vectors_config=models.VectorParams(
            size=vecs.shape[1], distance=models.Distance.COSINE
        ),
    )
    client.create_payload_index(
        name, "audience", models.PayloadSchemaType.KEYWORD
    )  # (1)
    client.upsert(
        name,
        points=[
            models.PointStruct(
                id=n, vector=v.tolist(), payload={**p, "doc_id": i}
            )
            for n, (i, v, p) in enumerate(zip(ids, vecs, payloads))
        ],
    )
    return client


def search_qdrant(
    client, q: np.ndarray, k: int, audience: list[str], name: str = "help"
):
    from qdrant_client import models

    hits = client.query_points(
        name,
        query=q.tolist(),
        limit=k,
        query_filter=models.Filter(
            must=[
                models.FieldCondition(
                    key="audience", match=models.MatchAny(any=audience)
                )
            ]
        ),
    )  # (2)
    return [h.payload["doc_id"] for h in hits.points]


# --8<-- [end:qdrant]
