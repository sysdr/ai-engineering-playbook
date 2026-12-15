"""Part IX figures, drawn in the book's line-art style (see linekit.py).

    python book/figures/part9_figs.py      # writes book/figures/part9/*.svg
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from linekit import *          # noqa: E402,F403
from part6_figs import bar, dot, hbars, line, note, poly  # noqa: E402,F401
from part1_figs import axes  # noqa: E402

OUT = HERE / "part9"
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



def _src(folder):
    for p in (HERE.parents[1] / "chapters" / folder / "src",
              HERE.parents[1] / "packages" / "playbook" / "src"):
        if str(p) not in sys.path:
            sys.path.insert(0, str(p))


# ---------------------------------------------------------------- Chapter 77
@fig("fig77-1")
def f77_1():
    W, H = 1000, 330
    o = head(W, H)
    stages = [("screen", "30 min", "can you explain your work?"),
              ("coding", "45-60 min", "clean, tested code under time"),
              ("AI system design", "45-60 min", "size, design, evals, failure"),
              ("depth", "45 min", "LLMs, retrieval, agents"),
              ("project deep dive", "45 min", "numbers you moved, and why"),
              ("product and team", "45 min", "judgment, tradeoffs, ownership")]
    for i, (t, dur, sig) in enumerate(stages):
        x = 15 + i * 163
        o += text(x + 75, 28, dur, 9, 600, MUTED)
        o += node(x, 40, 150, 56, t, accent=i in (2, 4), size=10.5)
        o += text(x + 75, 116, sig.split(", ")[0] if len(sig) > 28 else sig, 9, 500, INK)
        if len(sig) > 28:
            o += text(x + 75, 132, ", ".join(sig.split(", ")[1:]), 9, 500, INK)
        if i < 5:
            o += path([(x + 150, 68), (x + 163, 68)], muted=True)
    o += text(20, 180, "WHAT EACH STAGE IS REALLY CHECKING", 9, 600, MUTED, anchor="start", spacing="1")
    for i, (t, sub) in enumerate([("evidence", "links and numbers, not adjectives"),
                                  ("judgment", "what you chose not to build"),
                                  ("measurement", "evals before opinions"),
                                  ("communication", "simple words, in order")]):
        o += node(15 + i * 246, 196, 230, 64, t, sub, size=10.5, accent=True)
    o += text(500, 300, "Every part of this book ends in something you can show for one of these.", 10, 500,
              INK)
    return o + "</svg>"


@fig("fig77-2")
def f77_2():
    W, H = 1000, 300
    o = head(W, H)
    _src("ch77-hiring-map")
    from spoke_hire.mapping import gap_plan, read_posting
    import pathlib
    text_ = (HERE.parents[1] / "chapters/ch77-hiring-map/postings/ai-engineer.txt").read_text()
    plan = gap_plan(read_posting(text_))
    cols = {"must": [], "nice": []}
    for skill, st, _ in plan:
        cols["must" if skill.endswith("(must)") else "nice"].append((skill.rsplit(" (", 1)[0], st))
    o += text(20, 24, "MUST HAVE", 9, 600, MUTED, anchor="start", spacing="1")
    for i, (sk, st) in enumerate(cols["must"]):
        x = 15 + (i % 5) * 150
        y = 38 + (i // 5) * 62
        o += node(x, y, 140, 50, sk, st, accent=st == "proven", dashed=st == "missing", size=9.5)
    o += text(20, 184, "NICE TO HAVE", 9, 600, MUTED, anchor="start", spacing="1")
    for i, (sk, st) in enumerate(cols["nice"]):
        o += node(15 + i * 150, 198, 140, 50, sk, st, accent=st == "proven", dashed=st == "missing",
                  size=9.5)
    o += group(780, 38, 205, 210, "READING IT")
    for i, (t, col) in enumerate([("solid blue: proven", ACCENT), ("link and a number", INK), ("", INK),
                                  ("solid: claimed", INK), ("add a link, a number", INK), ("", INK),
                                  ("dashed: missing", INK), ("study, then build", INK)]):
        o += text(798, 74 + i * 21, t, 9.5, 700 if i % 3 == 0 else 500, col, anchor="start")
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 78
@fig("fig78-1")
def f78_1():
    W, H = 1000, 230
    o = head(W, H)
    steps = [("requirements", 5, "scope, speed"), ("sizing", 5, "load and $"),
             ("architecture", 10, "boxes and data flow"), ("deep dive", 12, "the riskiest part"),
             ("evals and failures", 8, "how you know, what breaks"), ("tradeoffs", 5, "what you skip")]
    x, scale = 20, 960 / 45
    o += text(20, 18, "A 45-MINUTE DESIGN ROUND", 9, 600, MUTED, anchor="start", spacing="1")
    for i, (t, m, sub) in enumerate(steps):
        w = m * scale
        o += text(x + (w - 6) / 2, 38, f"{m} min", 8.5, 600, MUTED)
        o += node(x, 46, w - 6, 70, t, sub, accent=i in (1, 4), size=9.5)
        x += w
    o += path([(20, 150), (974, 150)], muted=True)
    for t in range(0, 46, 5):
        tx = 20 + t * scale
        o += text(tx, 168, f"{t}", 8.5, 500, MUTED)
    o += text(500, 206, "Most weak answers skip the blue boxes: no numbers, and no plan for how it fails.", 10,
              500, INK)
    return o + "</svg>"


@fig("fig78-2")
def f78_2():
    W, H = 1000, 360
    o = head(W, H)
    o += node(20, 140, 110, 56, "customer", "chat, email")
    o += path([(130, 168), (165, 168)])
    o += node(165, 140, 120, 56, "gateway", "auth, rate limits")
    o += path([(285, 168), (320, 168)])
    o += node(320, 140, 130, 56, "router", "small or large", accent=True)
    o += path([(450, 168), (490, 168)])
    o += group(490, 40, 300, 260, "ANSWER")
    o += node(510, 74, 120, 52, "retrieval", "hybrid, top 5")
    o += node(650, 74, 120, 52, "order tools", "user's own token")
    o += node(510, 150, 260, 52, "model", "prompt cache 50%", accent=True)
    o += node(510, 226, 260, 52, "guardrails", "injection, PII, approvals")
    o += path([(570, 126), (570, 150)], muted=True)
    o += path([(710, 126), (710, 150)], muted=True)
    o += path([(640, 202), (640, 226)], muted=True)
    o += store(820, 60, 150, 60, "help index", "for retrieval")
    o += store(820, 140, 150, 60, "orders DB", "for order tools")
    o += node(820, 226, 150, 52, "staff approval", "refunds over $50", dashed=True)
    o += path([(790, 252), (820, 252)])
    o += node(165, 250, 285, 52, "evals and traces", "60 golden questions, A/B online", accent=True)
    o += path([(490, 276), (450, 276)], muted=True, dashed=True)
    o += text(500, 336, "1.4 turns a second at peak · about $2,300 a month · under 1 cent a conversation", 10, 600,
              INK)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 79
@fig("fig79-1")
def f79_1():
    W, H = 1000, 360
    o = head(W, H)
    rows = [("read", 5, "ask once"), ("smallest working path", 20, "ask, retrieve, answer, cite"),
            ("eval on the data", 10, "numbers before polish"), ("one improvement", 15, "measured, kept or dropped"),
            ("write-up", 10, "run, results, decisions, limits")]
    x, scale = 20, 960 / 60
    o += text(20, 18, "A 60-MINUTE TAKE-HOME", 9, 600, MUTED, anchor="start", spacing="1")
    for i, (t, m, sub) in enumerate(rows):
        w = m * scale
        o += text(x + (w - 6) / 2, 38, f"{m} min", 8.5, 600, MUTED)
        o += node(x, 46, w - 6, 70, t, sub, accent=i in (2, 4), size=9.5)
        x += w
    o += path([(20, 140), (974, 140)], muted=True)
    for t in range(0, 61, 10):
        o += text(20 + t * scale, 158, f"{t}", 8.5, 500, MUTED)
    o += group(20, 190, 460, 140, "WHAT REVIEWERS OPEN FIRST")
    for i, t in enumerate(["the write-up: can I run it in one command?", "the results: is there a number?",
                           "the tests: do they check behavior?", "the limits: do they know what is weak?"]):
        o += text(40, 230 + i * 24, t, 9.5, 500, INK, anchor="start")
    o += group(520, 190, 460, 140, "WHAT LOSES THE OFFER")
    for i, t in enumerate(["a framework you cannot debug in time", "no eval, so no way to compare",
                           "polish before the basic path works", "secrets or keys in the code"]):
        o += text(540, 230 + i * 24, t, 9.5, 500, INK, anchor="start")
    return o + "</svg>"


@fig("fig79-2")
def f79_2():
    W, H = 1000, 380
    o = head(W, H)
    _src("ch79-coding-rounds")
    from spoke_takehome.evals import evaluate
    ts = [0.0, 2.0, 3.0, 4.0, 5.0, 6.0, 8.0]
    res = [evaluate(t) for t in ts]
    x0, y0, w, h = 110, 30, 620, 270
    o += axes(x0, y0, w, h, "abstain threshold (top BM25 score)", "share of questions", yoff=56)
    X = lambda t: x0 + t / 8 * w
    Y = lambda v: y0 + h - v * h
    for v in (0, 0.25, 0.5, 0.75, 1.0):
        o += line(x0, Y(v), x0 + w, Y(v)) if v else ""
        o += text(x0 - 10, Y(v) + 3, f"{v:.0%}", 8.5, 500, MUTED, anchor="end")
    for t in ts:
        o += text(X(t), y0 + h + 16, f"{t:g}", 8.5, 500, MUTED)
    series = [("abstained out of scope", ACCENT, False), ("cited right", INK, False),
              ("wrongly abstained", WARN, True)]
    for name, col, dash in series:
        pts = [(X(t), Y(r[name])) for t, r in zip(ts, res)]
        o += poly(pts, col, dashed=dash)
        for px, py in pts:
            o += dot(px, py, 3.5, col)
    o += line(X(5), y0, X(5), y0 + h, MUTED, 1.2, dashed=True)
    o += text(X(5) + 6, y0 + 12, "chosen: 5.0", 9, 700, INK, anchor="start")
    for i, (name, col, dash) in enumerate(series):
        y = 70 + i * 34
        o += poly([(770, y), (800, y)], col, dashed=dash) + text(810, y + 4, name, 9.5, 600, INK, anchor="start")
    r5 = res[ts.index(5.0)]
    o += note(870, 200, f"at 5.0: {r5['abstained out of scope']:.0%} of off-topic", INK, 9)
    o += note(870, 218, f"questions refused, {r5['wrongly abstained']:.0%} of good", INK, 9)
    o += note(870, 236, "ones lost", INK, 9)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 80
@fig("fig80-1")
def f80_1():
    W, H = 1000, 330
    o = head(W, H)
    o += group(20, 20, 520, 290, "ONE PROJECT, AS A REVIEWER READS IT")
    parts = [("problem", "Answer customer questions from 46 help articles."),
             ("result", "recall@5 0.92 on 50 questions, up from 0.88"),
             ("reproduce", "uv run spoke-capstone report"),
             ("demo", "a 2-minute recording"),
             ("limitation", "misses synonyms like 'send back' for 'return'"),
             ("code", "a public repository")]
    for i, (k, v) in enumerate(parts):
        y = 56 + i * 40
        acc = k in ("result", "limitation")
        o += node(40, y, 110, 30, k, accent=acc, size=9.5)
        o += text(166, y + 19, v, 9.5, 500, INK, anchor="start")
    o += group(580, 20, 400, 290, "WHAT EACH LINE ANSWERS")
    for i, t in enumerate(["can I understand it in ten seconds?", "did it work, and how well?",
                           "can I check it myself?", "can I see it without installing?",
                           "do they know where it is weak?", "is the code real and readable?"]):
        o += text(600, 75 + i * 40, f"{i + 1}.  {t}", 9.5, 500, INK, anchor="start")
    return o + "</svg>"


@fig("fig80-2")
def f80_2():
    W, H = 1000, 300
    o = head(W, H)
    _src("ch77-hiring-map"); _src("ch78-system-design"); _src("ch79-coding-rounds"); _src("ch80-portfolio")
    from spoke_portfolio.lint import feature, lint
    from spoke_portfolio.manifest import PROJECTS
    top = [p.name for p in feature(PROJECTS, ["python", "sql and data", "rag", "evals", "llmops",
                                              "cost and latency", "agents and tools", "security",
                                              "system design"])]
    parts = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII"]
    for i, (p, part) in enumerate(zip(PROJECTS, parts)):
        x = 20 + (i % 4) * 245
        y = 30 + (i // 4) * 110
        issues = lint(p)
        sub = "featured" if p.name in top else ("fix: " + issues[0].split(" link")[0] if issues else "ready")
        o += text(x + 112, y + 2, f"PART {part}", 8.5, 600, MUTED, spacing="1")
        o += node(x, y + 10, 225, 62, p.name, sub, accent=p.name in top, dashed=bool(issues), size=10)
    o += text(500, 270, "Featured for the AI engineer posting: the three ready projects that cover the most "
              "of its must-haves.", 10, 500, INK)
    return o + "</svg>"


# ---------------------------------------------------------------- Part opener
@fig("open")
def f_open():
    W, H = 760, 150
    o = head(W, H).replace(f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>', "")
    steps = ["What they test", "System design", "Coding rounds", "Portfolio"]
    for i, s in enumerate(steps):
        x = 4 + i * 190
        o += node(x, 44, 165, 52, s, accent=True, size=11)
        if i < len(steps) - 1:
            o += path([(x + 165, 70), (x + 190, 70)], accent=True)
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
