"""Part VII figures, drawn in the book's line-art style (see linekit.py).

    python book/figures/part7_figs.py      # writes book/figures/part2/*.svg
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from linekit import *          # noqa: E402,F403
from part6_figs import bar, dot, hbars, line, note, poly  # noqa: E402,F401
from part1_figs import axes  # noqa: E402

OUT = HERE / "part7"
FIGS = {}


def fig(name):
    def deco(f):
        FIGS[name] = f
        return f
    return deco


def pieces(x, y, parts, acc=(), size=10, h=26, pad=10):
    """A row of token boxes; returns svg and the x after the last box."""
    o = ""
    for i, p in enumerate(parts):
        w = len(p) * size * FS * 0.62 + pad
        a = i in acc
        o += (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{ACCENT_BG if a else "#FFFFFF"}" '
              f'stroke="{ACCENT if a else INK}" stroke-width="1.2"/>')
        o += text(x + w / 2, y + h / 2 + 0.5, p.replace(" ", "␣"), size, 500, INK, family=MONO)
        x += w + 4
    return o, x


# ---------------------------------------------------------------- Chapter 64
@fig("fig64-1")
def f64_1():
    W, H = 1000, 430
    o = head(W, H)
    o += node(15, 170, 110, 60, "web, app", "3 replicas", size=10.5)
    o += node(150, 170, 120, 60, "API", "3 replicas, 8 s", size=10.5)
    o += path([(125, 200), (150, 200)]) + path([(270, 200), (300, 200)])
    o += group(300, 20, 430, 300, "ORCHESTRATOR")
    steps = [("redact", "Chapter 49"), ("route", "small model"), ("retrieve", "hybrid, Part III"),
             ("answer", "middle model"), ("check", "guardrails")]
    for i, (t, sub) in enumerate(steps):
        x = 315 + (i % 3) * 140
        y = 55 + (i // 3) * 120
        o += node(x, y, 120, 60, t, sub, accent=t in ("answer", "redact"), size=10.5)
    o += path([(435, 85), (455, 85)]) + path([(575, 85), (595, 85)])
    o += path([(655, 115), (655, 150), (375, 150), (375, 175)])
    o += path([(435, 205), (455, 205)])
    o += node(330, 258, 370, 48, "model gateway: retries, fallback, breaker, cache, ledger",
              size=9.5, accent=True)
    o += node(770, 30, 215, 55, "provider A", "main models, EU + US", size=10)
    o += node(770, 100, 215, 55, "provider B", "fallback", size=10)
    o += store(770, 175, 100, 70, "vectors", "2 replicas")
    o += store(885, 175, 100, 70, "orders", "read-only tool")
    o += path([(700, 282), (750, 282), (750, 57), (770, 57)], accent=True)
    o += path([(750, 127), (770, 127)], muted=True, dashed=True)
    o += path([(730, 210), (770, 210)], muted=True)
    o += group(15, 340, 970, 82, "CONTROL PLANE")
    for i, (t, sub) in enumerate([("eval gate", "blocks bad changes"), ("traces", "every step"),
                                  ("cost ledger", "per feature"), ("risk register", "Chapter 67")]):
        o += node(175 + i * 200, 362, 180, 46, t, sub, size=10)
    return o + "</svg>"


@fig("fig64-2")
def f64_2():
    W, H = 1000, 330
    o = head(W, H)
    steps = [("1,000,000", "monthly users"), ("2,400,000", "messages a month"), ("4.6 / s", "busiest minute"),
             ("712,500", "middle-model tokens/min"), ("$10,372", "model cost a month")]
    for i, (big, sub) in enumerate(steps):
        x = 15 + i * 197
        o += node(x, 30, 180, 70, big, sub, accent=i == 4, size=13)
        if i < 4:
            o += path([(x + 180, 65), (x + 197, 65)])
    o += text(20, 140, "REVIEW FINDINGS", 9, 600, MUTED, anchor="start", spacing="1")
    for i, (name, counts) in enumerate([("v1", (4, 9, 2)), ("v2", (0, 0, 0))]):
        y = 160 + i * 60
        o += text(60, y + 17, name, 11, 700, INK, anchor="end")
        x = 75
        for n, kind in zip(counts, ("blocker", "major", "minor")):
            if n:
                o += bar(x, y, n * 38, 34, warn=kind == "blocker", hatch=kind == "minor")
                o += text(x + n * 19, y + 17, f"{n} {kind}", 9, 600, INK)
            x += n * 38
        if not any(counts):
            o += text(80, y + 17, "no findings", 10, 600, ACCENT, anchor="start")
    o += group(660, 130, 325, 180, "WHAT THE REVIEW CAUGHT")
    for i, s_ in enumerate(["single replicas on the hot path", "personal data sent unredacted",
                            "no fallback, breaker or timeout", "EU data processed in the US",
                            "no eval gate, no owners"]):
        o += text(680, 170 + i * 28, s_, 9.5, 500, INK, anchor="start")
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 65
@fig("fig65-1")
def f65_1():
    W, H = 1000, 330
    o = head(W, H)
    steps = [("spoke-platform new", "folder in 1 minute"), ("lint in CI", "8 rules"),
             ("eval gate", "pass rate on 20+ cases"), ("gateway alias", "budget, keys, logs"),
             ("deploy", "owner gets paged")]
    for i, (t, sub) in enumerate(steps):
        x = 15 + i * 197
        o += node(x, 40, 180, 64, t, sub, accent=i in (0, 2), size=10.5)
        if i < 4:
            o += path([(x + 180, 72), (x + 197, 72)], accent=True)
    o += text(20, 150, "WHAT THE TEAM WRITES", 9, 600, MUTED, anchor="start", spacing="1")
    o += text(520, 150, "WHAT THE PLATFORM GIVES FOR FREE", 9, 600, MUTED, anchor="start", spacing="1")
    own = ["prompt.txt: the task, in its own words", "evals/cases.jsonl: 20+ real cases",
           "feature.toml: owner, data class, budget"]
    free = ["one gateway: retries, fallback, caching (Ch. 12)", "redaction before any provider (Ch. 49)",
            "traces and a cost line per feature (Ch. 42)", "the same eval runner and dashboard (Part V)"]
    for i, s_ in enumerate(own):
        o += node(15, 168 + i * 50, 470, 40, s_, size=10)
    for i, s_ in enumerate(free):
        o += node(515, 168 + i * 38, 470, 32, s_, size=9.5, accent=True)
    return o + "</svg>"


@fig("fig65-2")
def f65_2():
    W, H = 1000, 330
    o = head(W, H)
    o += text(20, 22, "GAPS ACROSS 8 FEATURES, BY HOURS TO FIX AFTER LAUNCH", 9, 600, MUTED,
              anchor="start", spacing="1")
    rows = [("evals (3)", 36), ("redaction (2)", 32), ("kinds (5)", 20), ("alias (3)", 6),
            ("gate (3)", 6), ("budget (2)", 2), ("owner (2)", 2)]
    o += hbars(10, 40, rows, 12, h=26, gap=12, label_w=130, fmt="{} h", top=2)
    o += group(640, 40, 345, 260, "THE FLEET")
    for i, (n, ok) in enumerate([("spoke-chat", 1), ("returns-triage", 1), ("search-rewrite", 1),
                                 ("product-copy", 0), ("review-summary", 0), ("store-staff-qa", 0),
                                 ("invoice-extract", 0), ("hr-policy-bot", 0)]):
        y = 80 + i * 27
        o += text(665, y, n, 10, 500, INK, anchor="start", family=MONO)
        o += text(965, y, "on path" if ok else "gaps", 9.5, 700, ACCENT if ok else MUTED, anchor="end")
    return o + "</svg>"


# ---------------------------------------------------------------- Part opener
@fig("open")
def f_open():
    W, H = 760, 150
    o = head(W, H).replace(f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>', "")
    steps = ["Architect", "Platform", "Identity", "Govern", "Safety", "Research", "Economics", "Lead"]
    for i, s in enumerate(steps):
        x = 4 + i * 95
        o += node(x, 44, 80, 52, s, accent=True, size=10)
        if i < len(steps) - 1:
            o += path([(x + 80, 70), (x + 95, 70)], accent=True)
    return o + "</svg>"


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    only = sys.argv[1:]
    import xml.etree.ElementTree as ET
    for name, f in FIGS.items():
        if not only or any(name.startswith(p) for p in only):
            svg = f()
            ET.fromstring(svg)
            (OUT / f"{name}.svg").write_text(svg)
    print(len(FIGS), "figures")
