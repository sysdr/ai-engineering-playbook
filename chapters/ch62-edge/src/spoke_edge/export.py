"""Export the student router to one JSON file a browser can load.

Matrices are stored as int8 with one float scale per column; vectors stay
float32. The tokenizer's merges travel in the same file, because a model
without its exact tokenizer is a model that silently gives wrong answers."""

from __future__ import annotations
import base64
import json
import pathlib
import numpy as np
from spoke_gpt.base import WEIGHTS
from spoke_gpt.tensor import Tensor
from spoke_tune.tickets import INTENTS
from spoke_distill.student import SMALL

STUDENT = pathlib.Path(__import__("spoke_distill").__file__).parent / "weights" / "student.npz"


def load_student() -> dict:
    z = np.load(STUDENT)
    return {k: Tensor(z[k]) for k in z.files}


def _b64(a: np.ndarray) -> str:
    return base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()


# --8<-- [start:export]
def export(p: dict, path: pathlib.Path) -> dict:
    tensors = {}
    for k, t in p.items():
        w = t.data.astype(np.float32)
        if w.ndim == 2:
            scale = np.abs(w).max(axis=0) / 127 + 1e-12  # (1) one scale per column
            q = np.round(w / scale).astype(np.int8)
            tensors[k] = {"shape": w.shape, "int8": _b64(q),
                          "scale": _b64(scale.astype(np.float32))}
        else:
            tensors[k] = {"shape": w.shape, "f32": _b64(w)}
    doc = {"config": SMALL.__dict__, "intents": INTENTS, "tensors": tensors,
           "merges": json.loads((WEIGHTS / "tokenizer.json").read_text())}  # (2) tokenizer ships too
    path.write_text(json.dumps(doc, separators=(",", ":")))
    return doc
# --8<-- [end:export]


def dequantized(doc: dict) -> dict:
    """What the browser will compute with: the int8 weights, scaled back."""
    out = {}
    for k, t in doc["tensors"].items():
        if "int8" in t:
            q = np.frombuffer(base64.b64decode(t["int8"]), np.int8).reshape(t["shape"])
            s = np.frombuffer(base64.b64decode(t["scale"]), np.float32)
            out[k] = Tensor(q.astype(np.float32) * s)
        else:
            out[k] = Tensor(np.frombuffer(base64.b64decode(t["f32"]), np.float32).reshape(t["shape"]).copy())
    return out
