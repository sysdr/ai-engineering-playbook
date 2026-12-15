import numpy as np
from spoke_gpt import base, model
from spoke_gpt.tensor import no_grad
from spoke_vision import images, train, vlm


def test_images_are_valid_and_classes_differ():
    x, y = images.dataset(40)
    assert x.shape == (40, 32, 32) and 0 <= x.min() and x.max() <= 1
    means = {l: x[[i for i, t in enumerate(y) if t == l]].mean(0) for l in images.LABELS}
    assert np.abs(means["flat tire"] - means["no damage"]).sum() > 5


def test_patches_tile_the_image_exactly():
    img = np.arange(32 * 32, dtype=np.float32).reshape(1, 32, 32)
    p = vlm.patches(img)
    assert p.shape == (1, 16, 64)
    np.testing.assert_array_equal(p[0, 1].reshape(8, 8), img[0, :8, 8:16])


def test_image_tokens_change_the_text_predictions():
    tok, p, cfg = base.load_base()
    enc = vlm.new_encoder(cfg.d)
    X, _, _ = vlm.text_arrays(tok, ["flat tire"], cfg.ctx - vlm.N_PATCHES)
    imgs, _ = images.dataset(2)
    with no_grad():
        a = model.forward(p, X, cfg, prefix=vlm.encode(enc, imgs[:1])).data
        b = model.forward(p, X, cfg, prefix=vlm.encode(enc, imgs[1:])).data
    assert a.shape[1] == vlm.N_PATCHES + X.shape[1] and not np.allclose(a, b)


def test_a_short_run_beats_chance():
    tok, p, cfg = base.load_base(trainable=False)
    enc = vlm.new_encoder(cfg.d)
    x, y = images.dataset(400)
    train.train(p, enc, cfg, tok, x, y, steps=200)
    tx, ty = images.dataset(80, seed=9)
    pred = vlm.classify(p, enc, cfg, tok, tx)
    assert np.mean([a == b for a, b in zip(pred, ty)]) > 0.38  # chance is 0.25
