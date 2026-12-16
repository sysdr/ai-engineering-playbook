from playbook import llm
from spoke_see import ask, docs, images, screens, sim


def test_prepare_never_upscales_and_counts_tokens():
    img = screens.draw(0)
    block, tokens = images.prepare(img, 1568)
    small = images.decode(block)
    assert max(small.size) == 1568 and tokens == images.image_tokens(*small.size)
    _, t = images.prepare(img.resize((300, 650)), 1568)
    assert t == images.image_tokens(300, 650)


def test_pixel_cap_keeps_big_pages_near_1600_tokens():
    s = images.fit((1275, 1650), 1568)
    assert images.image_tokens(round(1275 * s), round(1650 * s)) <= 1600


def test_message_puts_image_before_question():
    fake = sim.model()
    with llm.use(fake):
        ask.ask(screens.draw(1), "What is the error code?")
    content = fake.calls[0][-1]["content"]
    assert content[0]["type"] == "image_url" and content[1]["type"] == "text"


def test_resolution_trades_accuracy_for_tokens():
    rows = {r["edge"]: r for r in ask.sweep()}
    assert rows[1568]["right"] == 20 and rows[400]["right"] < rows[800]["right"] < 20
    assert rows[800]["wrong"] > 0                    # misreads, not just refusals
    assert rows[400]["tokens"] < rows[800]["tokens"] < rows[1568]["tokens"]


def test_pdfs_route_by_text_layer():
    routes = {name: docs.route(pdf) for name, pdf in docs.samples()}
    assert all(r["path"] == "text" for n, r in routes.items() if n.startswith("digital"))
    assert all(r["path"] == "image" for n, r in routes.items() if n.startswith("scanned"))
    assert "TOTAL 95.26" in routes["digital-0"]["content"]
    assert routes["scanned-0"]["tokens"] > 30 * routes["digital-0"]["tokens"]
