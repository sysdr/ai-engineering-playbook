"""Getting an image into a model: resize, encode, and know what it costs before you send it."""

from __future__ import annotations

import base64
import io
import math

from PIL import Image


# --8<-- [start:prepare]
def prepare(img: Image.Image, max_edge: int = 1568) -> tuple[dict, int]:
    """Return a message content block and its estimated input tokens."""
    scale = fit(img.size, max_edge)                            # (1) never upscale
    if scale < 1.0:
        size = (round(img.width * scale), round(img.height * scale))
        img = img.resize(size, Image.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, format="PNG")                                # (2) PNG keeps text sharp
    data = base64.b64encode(buf.getvalue()).decode()
    block = {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{data}"}}
    return block, image_tokens(*img.size)


def fit(size: tuple[int, int], max_edge: int) -> float:
    w, h = size                                                # long edge and about 1.15 MP
    return min(1.0, max_edge / max(w, h), math.sqrt(1_150_000 / (w * h)))


def image_tokens(width: int, height: int) -> int:
    return math.ceil(width * height / 750)                     # (3) about 1,600 at 1568 px
# --8<-- [end:prepare]


def decode(block: dict) -> Image.Image:
    data = block["image_url"]["url"].split(",", 1)[1]
    return Image.open(io.BytesIO(base64.b64decode(data)))
