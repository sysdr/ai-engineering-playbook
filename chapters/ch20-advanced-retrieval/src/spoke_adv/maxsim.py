"""Late interaction, the scoring rule behind ColBERT and ColPali."""

import numpy as np


# --8<-- [start:maxsim]
def maxsim(query_vecs: np.ndarray, doc_vecs: np.ndarray) -> float:
    """Each query token finds its best-matching piece of the document
    (a word for ColBERT, an image patch for ColPali); the matches add up."""
    return float((query_vecs @ doc_vecs.T).max(axis=1).sum())


# --8<-- [end:maxsim]
