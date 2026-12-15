import json
import shutil
import numpy as np
import pytest
from spoke_gpt import base
from spoke_tune import tickets
from spoke_distill import student
from spoke_edge import cli
from spoke_edge.export import dequantized, load_student


def test_export_is_small_and_carries_its_tokenizer(tmp_path):
    doc = cli.build(tmp_path)
    assert (tmp_path / "router.json").stat().st_size < 60_000
    assert len(doc["merges"]) == 256 and doc["intents"] == tickets.INTENTS


def test_int8_export_routes_like_the_float_model(tmp_path):
    doc = cli.build(tmp_path)
    tok = base.tokenizer()
    texts = [t for t, _ in tickets.make(200, "test")]
    a = student.predict(load_student(), student.SMALL, tok, texts)
    b = student.predict(dequantized(doc), student.SMALL, tok, texts)
    assert np.mean([x == y for x, y in zip(a, b)]) > 0.97


@pytest.mark.skipif(shutil.which("node") is None, reason="needs Node to run the browser code")
def test_browser_code_agrees_with_python(tmp_path):
    doc = cli.build(tmp_path)
    tok = base.tokenizer()
    texts = [t for t, _ in tickets.make(60, "test")] + ["Ünïcode café ✓ order SC-12345"]
    py = student.predict(dequantized(doc), student.SMALL, tok, texts)
    js = cli.run_js(tmp_path, texts)["results"]
    assert py == [r["intent"] for r in js]
