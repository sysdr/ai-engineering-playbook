"""Part II figures, drawn in the book's line-art style (see linekit.py).

    python book/figures/part2_figs.py      # writes book/figures/part2/*.svg
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from linekit import *          # noqa: E402,F403
from part6_figs import bar, dot, hbars, line, note, poly  # noqa: E402,F401
from part1_figs import axes  # noqa: E402

OUT = HERE / "part2"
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


# ---------------------------------------------------------------- Chapter 8
@fig("fig08-1")
def f08_1():
    W, H = 1000, 400
    o = head(W, H)
    o += text(20, 22, "WHAT THE MODEL SEES: TOKENS FROM A TOKENIZER TRAINED ON THE SHOP'S PAGES", 9, 600, MUTED,
              anchor="start", spacing="1")
    rows = [("My chain keeps falling off", ["M", "y", " chain", " ke", "e", "ps", " f", "all", "ing", " off"], (2, 9)),
            ("SC-TR-4040", ["SC", "-", "T", "R", "-", "4", "0", "4", "0"], ()),
            ("$1,999.00", [" $", "1", ",", "9", "9", "9", ".", "0", "0"], ())]
    for i, (_, ps, acc) in enumerate(rows):
        y = 45 + i * 44
        s, x = pieces(20, y, ps, acc)
        o += s + text(x + 10, y + 13, f"{len(ps)} tokens", 9.5, 600, MUTED, anchor="start")
    o += note(760, 66, "common words become one token", ACCENT, 9, weight=600)
    o += note(760, 112, "part numbers and prices", WARN, 9, weight=600)
    o += note(760, 130, "split into single characters", WARN, 9, weight=600)
    o += line(20, 190, 980, 190, GRID)
    o += text(20, 212, "TOKENS PER CHARACTER, SAME TOKENIZER", 9, 600, MUTED, anchor="start", spacing="1")
    data = [("English", 10 / 26), ("Spanish", 17 / 32), ("prices", 17 / 29), ("part numbers", 9 / 10),
            ("Chinese", 21 / 7)]
    o += hbars(20, 230, [(k, v) for k, v in data], 180, h=22, gap=9, label_w=130, fmt="{:.2f}",
               warn_rows=(4,))
    o += group(770, 210, 215, 175, "WHY IT MATTERS")
    for i, s in enumerate(["you pay per token", "the window is counted", "in tokens", "Chinese here costs",
                           "8x English per character"]):
        o += note(877, 250 + i * 26, s, INK if i < 3 else WARN, 9.5, weight=500 if i < 3 else 600)
    return o + "</svg>"


ATT = [[1.00], [0.22, 0.78], [0.01, 0.01, 0.99], [0.01, 0.02, 0.02, 0.96], [0.08, 0.32, 0.01, 0.04, 0.55],
       [0.03, 0.01, 0.22, 0.04, 0.01, 0.68], [0.07, 0.03, 0.00, 0.02, 0.02, 0.02, 0.84]]


@fig("fig08-2")
def f08_2():
    W, H = 1000, 400
    o = head(W, H)
    words = ["my", "chain", "slips", "when", "it", "is", "wet"]
    x0, y0, c = 110, 60, 42
    o += text(x0, 22, "ATTENTION WEIGHTS: EACH ROW SUMS TO 1", 9, 600, MUTED, anchor="start", spacing="1")
    for j, w in enumerate(words):
        o += text(x0 + j * c + c / 2, y0 - 12, w, 9.5, 600, INK)
    for i, w in enumerate(words):
        o += text(x0 - 10, y0 + i * c + c / 2, w, 9.5, 600, ACCENT if w == "it" else INK, anchor="end")
        for j in range(7):
            x, y = x0 + j * c, y0 + i * c
            if j > i:
                o += f'<rect x="{x}" y="{y}" width="{c}" height="{c}" fill="url(#hatch)" stroke="{FAINT}"/>'
                continue
            v = ATT[i][j]
            g = int(255 - v * 200)
            fill = f"rgb({g},{int(255 - v * 120)},255)"
            o += f'<rect x="{x}" y="{y}" width="{c}" height="{c}" fill="{fill}" stroke="{FAINT}"/>'
            o += text(x + c / 2, y + c / 2, f"{v:.2f}", 8, 600, "#FFFFFF" if v > 0.6 else INK)
    o += (f'<rect x="{x0 + c}" y="{y0 + 4 * c}" width="{c}" height="{c}" fill="none" stroke="{WARN}" '
          f'stroke-width="2.4"/>')
    o += note(x0 + 3.5 * c, y0 + 7 * c + 22, "hatched: the future, masked out", MUTED, 9)
    o += note(x0 + 3.5 * c, y0 + 7 * c + 40, "“it” puts 0.32 of its attention on “chain”", WARN, 9, weight=600)
    o += group(470, 40, 515, 330, "ONE ATTENTION STEP")
    steps = [("each token → three vectors", "query: what I look for · key: what I offer · value: what I carry"),
             ("score every pair", "query · key, divided by √d"),
             ("mask and softmax", "no future tokens; each row becomes weights"),
             ("mix the values", "new token = weighted sum of the rows it attends to")]
    for i, (s, sub) in enumerate(steps):
        y = 70 + i * 72
        o += node(495, y, 465, 54, s, sub, accent=i == 3, size=11)
        if i < 3:
            o += path([(727, y + 54), (727, y + 72)])
    return o + "</svg>"


SAMP = [("greedy", 0.16, 0.0), ("T = 0.7", 0.68, 0.2), ("T = 1.0", 0.92, 2.1), ("T = 1.5", 0.99, 4.6),
        ("T = 1.0, top-p 0.9", 0.86, 1.4)]


@fig("fig08-3")
def f08_3():
    W, H = 1000, 360
    o = head(W, H)
    x0, y0, w, h = 90, 30, 520, 260
    o += axes(x0, y0, w, h, "distinct words in the output (variety)", "broken characters, %")
    X = lambda v: x0 + v * w  # noqa: E731
    Y = lambda v: y0 + h - v / 5 * h  # noqa: E731
    for v in (0, 1, 2, 3, 4, 5):
        o += line(x0, Y(v), x0 + w, Y(v), GRID) + text(x0 - 8, Y(v), str(v), 8.5, 500, MUTED, anchor="end")
    for v in (0, 0.25, 0.5, 0.75, 1.0):
        o += text(X(v), y0 + h + 14, f"{v:.2f}", 8.5, 500, MUTED)
    o += poly([(X(d), Y(b)) for _, d, b in SAMP[:4]], FAINT, 1.4, dashed=True)
    for name, d, b in SAMP:
        top = "top-p" in name
        o += dot(X(d), Y(b), 5.5, ACCENT if top else (WARN if d < 0.3 or b > 4 else INK))
        dx, dy, anc = {"greedy": (12, -14, "start"), "T = 1.5": (-12, -14, "end"),
                       "T = 1.0, top-p 0.9": (-12, 16, "end")}.get(name, (-12, -14, "end"))
        o += text(X(d) + dx, Y(b) + dy, name, 9, 600, ACCENT if top else INK, anchor=anc)
    o += group(650, 30, 335, 290, "20 SAMPLES PER SETTING")
    for i, (s, c) in enumerate([("greedy repeats itself:", INK), ("the same few tokens, looping", WARN),
                                ("higher temperature: more", INK), ("variety and more garbage", INK),
                                ("top-p cuts the long tail:", INK), ("most of the variety, less junk", ACCENT)]):
        o += note(817, 70 + i * 26 + (i // 2) * 22, s, c, 9.5, weight=600 if c != INK else 500)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 9
CH9 = {"triage": [("haiku", 0.90, 0.06, 0.37), ("sonnet", 1.0, 1.23, 0.74), ("opus", 1.0, 2.46, 1.17)],
       "reply": [("haiku", 0.80, 0.28, 0.46), ("sonnet", 1.0, 5.72, 0.91), ("opus", 1.0, 11.44, 1.43)],
       "refund": [("haiku", 0.30, 0.25, 0.41), ("sonnet", 0.70, 5.03, 0.82), ("opus", 1.0, 190.07, 16.28)]}
BAR9 = {"triage": 0.90, "reply": 0.90, "refund": 0.95}
PICK9 = {"triage": "haiku", "reply": "sonnet", "refund": "opus"}


@fig("fig09-1")
def f09_1():
    import math
    W, H = 1000, 360
    o = head(W, H)
    for k, (task, rows) in enumerate(CH9.items()):
        x0, y0, w, h = 70 + k * 320, 40, 250, 230
        o += text(x0, 20, task.upper(), 9, 600, MUTED, anchor="start", spacing="1")
        o += axes(x0, y0, w, h, "$ per 10,000 tasks (log scale)", "accuracy" if k == 0 else "", yoff=40)
        X = lambda c: x0 + (math.log10(c) + 2) / 4.5 * w  # noqa: E731
        Y = lambda a: y0 + h - a * h  # noqa: E731
        for a in (0, 0.5, 1.0):
            o += line(x0, Y(a), x0 + w, Y(a), GRID) + text(x0 - 8, Y(a), f"{a:.0%}", 8.5, 500, MUTED, anchor="end")
        for c in (0.01, 1, 100):
            o += text(X(c), y0 + h + 14, f"{c:g}", 8.5, 500, MUTED)
        o += line(x0, Y(BAR9[task]), x0 + w, Y(BAR9[task]), WARN, 1.2, dashed=True)
        o += text(x0 + 8, Y(BAR9[task]) + 12, f"bar {BAR9[task]:.0%}", 8.5, 600, WARN, anchor="start")
        for name, a, c, _ in rows:
            pick = PICK9[task] == name
            o += dot(X(c), Y(a), 6 if pick else 4.5, ACCENT if pick else INK)
            dx, dy, anc = {"sonnet": (-8, 16, "end"), "opus": (8, 16, "start")}.get(name, (0, -14, "middle"))
            if a < 0.95:
                dx, dy, anc = 0, -14, "middle"
            if task == "refund" and name == "opus":
                dx, anc = -8, "end"
            o += text(X(c) + dx, Y(a) + dy, name, 9, 700 if pick else 500, ACCENT if pick else INK, anchor=anc)
    o += note(500, 346, "Blue: the cheapest model that clears the bar. Simulated profiles at December 2026 prices.",
              MUTED, 9)
    return o + "</svg>"


@fig("fig09-2")
def f09_2():
    W, H = 1000, 330
    o = head(W, H)
    steps = [("write the bar first", "accuracy and p95 per task"), ("run every model", "same 30 cases, same grader"),
             ("drop any that miss", "either bar"), ("take the cheapest", "re-run when prices move")]
    for i, (s, sub) in enumerate(steps):
        x = 20 + i * 240
        o += node(x, 30, 210, 70, s, sub, accent=i == 3, size=11.5)
        if i < 3:
            o += path([(x + 210, 65), (x + 240, 65)])
    o += group(20, 130, 460, 185, "WHAT THE NUMBERS SAY")
    for i, (s, c) in enumerate([("triage: the small model clears 90% at 1/20 the cost", INK),
                                ("replies: the middle model; the small one misses facts", INK),
                                ("refunds: only the large model with thinking passes,", INK),
                                ("at 38 times the cost and 16 seconds at p95", WARN)]):
        o += text(40, 170 + i * 34, s, 9.5, 600 if c == WARN else 500, c, anchor="start")
    o += group(510, 130, 470, 185, "THE BETTER MOVE FOR REFUNDS")
    for i, (s, c) in enumerate([("the hard part is arithmetic and rules,", INK),
                                ("which code does exactly and for free", INK),
                                ("give the middle model a refund tool", ACCENT),
                                ("(Chapter 13) and re-run the same cases", ACCENT)]):
        o += text(530, 170 + i * 34, s, 9.5, 600 if c == ACCENT else 500, c, anchor="start")
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 10
@fig("fig10-1")
def f10_1():
    W, H = 1000, 350
    o = head(W, H)
    x0, y0, w, h = 70, 30, 560, 240
    o += axes(x0, y0, w, h, "", "cases passing, of 30")
    o += note(x0 + w / 2, y0 + h + 54, "prompt version", MUTED, 9)
    Y = lambda v: y0 + h - v / 30 * h  # noqa: E731
    for v in (0, 10, 20, 30):
        o += line(x0, Y(v), x0 + w, Y(v), GRID) + text(x0 - 8, Y(v), str(v), 8.5, 500, MUTED, anchor="end")
    data = [("v1", 0, "no policy"), ("v2", 12, "+ policy"), ("v3", 28, "+ rules, example"),
            ("v4", 25, "“be warm”"), ("v5", 30, "+ 2 fixes")]
    for i, (v, n, sub) in enumerate(data):
        x = x0 + 30 + i * 108
        o += bar(x, Y(n), 70, Y(0) - Y(n), accent=v in ("v3", "v5"), warn=v == "v4")
        o += text(x + 35, Y(n) - 12, str(n), 10, 700, WARN if v == "v4" else INK)
        o += text(x + 35, y0 + h + 14, v, 9.5, 600, INK)
        o += text(x + 35, y0 + h + 30, sub, 8.5, 500, MUTED)
    o += group(660, 30, 325, 280, "WHAT EACH CHANGE DID")
    for i, (s_, c) in enumerate([("v2: the policy makes 12 answers right;", INK),
                                 ("paraphrased numbers fail the rest", MUTED),
                                 ("v3: rules and one example: 28", INK),
                                 ("v4: one friendly line breaks", WARN),
                                 ("all 3 safety replies (too long)", WARN),
                                 ("v5: two targeted fixes: 30", ACCENT),
                                 ("30/30 is a floor, not a proof", MUTED)]):
        o += text(680, 70 + i * 34, s_, 9.5, 600 if c in (WARN, ACCENT) else 500, c, anchor="start")
    return o + "</svg>"


@fig("fig10-2")
def f10_2():
    W, H = 1000, 380
    o = head(W, H)
    parts = [("role", "who is speaking, for whom", 50), ("context in tags", "<policy> … </policy>", 50),
             ("numbered rules", "one behavior each, testable", 110), ("examples", "the hard cases, shown", 70)]
    y = 20
    o += group(20, 10, 380, 350, "THE PROMPT, TOP TO BOTTOM")
    for i, (t, sub, hgt) in enumerate(parts):
        o += node(40, y + 25, 340, hgt - 6, t, sub.replace("<", "&lt;"), accent=i == 2, size=11)
        y += hgt + 12
    rows = [("role", "sets the voice and the audience", 45),
            ("context in tags", "p-cases: answers from the policy", 107),
            ("rule 1: quote numbers exactly", "fixes “a few days” for “3 to 5”", 155),
            ("rule 2: at most 3 sentences", "keeps safety replies short", 197),
            ("rules 3 to 6", "out of scope, no promises, stop riding, no leaks", 239),
            ("examples", "the 80-mile bike case (p16)", 305)]
    for i, (t, r, yy) in enumerate(rows):
        o += path([(380, yy + 25), (470, yy + 25)], muted=True)
        o += text(480, yy + 18, t, 9.5, 600, INK, anchor="start")
        o += text(480, yy + 36, r, 9, 500, MUTED, anchor="start")
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 11
@fig("fig11-1")
def f11_1():
    W, H = 1000, 380
    o = head(W, H)
    cols = [("NAIVE TRUNCATION", [("history (newest part)", 250, False, False), ("question", 26, True, False)],
             "cut from the front: rules and help gone"),
            ("NEWEST TURNS", [("rules", 26, True, False), ("3 help sections", 90, False, False),
                              ("recent turns only", 150, False, False), ("question", 26, True, False)],
             "order # said dozens of turns ago: gone"),
            ("BUDGETER", [("rules", 26, True, False), ("help sections that fit", 96, False, True),
                          ("case notes: order #6705", 34, True, True), ("last 4 turns", 50, False, False),
                          ("question", 26, True, False), ("unused", 44, False, False)],
             "everything needed, 796 tokens of 1,200")]
    for k, (title, blocks, foot) in enumerate(cols):
        x = 20 + k * 330
        o += text(x, 22, title, 9, 600, MUTED, anchor="start", spacing="1")
        y = 40
        for label, hgt, must, acc in blocks:
            if label == "unused":
                o += (f'<rect x="{x}" y="{y}" width="290" height="{hgt}" rx="4" fill="url(#hatch)" '
                      f'stroke="{FAINT}"/>')
                o += text(x + 145, y + hgt / 2, "room to spare", 9, 500, MUTED)
            else:
                o += node(x, y, 290, hgt - 4, label, accent=acc, size=9.5)
            y += hgt
        o += line(x - 6, 40, x - 6, 320, INK, 1.4)
        o += text(x + 145, 345, foot, 9, 600, WARN if k < 2 else ACCENT)
    o += note(500, 370, "Same 1,200-token budget, same chat. Top of each column is the start of the context.", MUTED, 9)
    return o + "</svg>"


@fig("fig11-2")
def f11_2():
    W, H = 1000, 320
    o = head(W, H)
    rows = [("naive truncation", 45, 0, 0), ("newest turns", 0, 80, 100), ("budgeter", 100, 90, 100)]
    heads = ["order # kept", "policy fact kept", "rules kept"]
    x0 = 200
    for j, hname in enumerate(heads):
        o += text(x0 + j * 250 + 75, 30, hname, 9.5, 600, MUTED)
    for i, (name, *vals) in enumerate(rows):
        y = 60 + i * 60
        o += text(x0 - 15, y + 16, name, 10, 600, ACCENT if name == "budgeter" else INK, anchor="end")
        for j, v in enumerate(vals):
            x = x0 + j * 250
            o += bar(x, y, 150, 32) + bar(x, y, 150 * v / 100, 32, accent=name == "budgeter", warn=v < 50)
            o += text(x + 160, y + 16, f"{v}%", 9.5, 700, INK, anchor="start")
    o += note(500, 270, "20 chats with 25 to 40 exchanges each, budget 1,200 tokens. The 10% the budgeter misses is a", MUTED, 9)
    o += note(500, 290, "retrieval miss: “swap it for a bigger frame” shares no words with the exchanges article.", MUTED, 9)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 12
@fig("fig12-1")
def f12_1():
    W, H = 1000, 340
    o = head(W, H)
    o += node(15, 120, 120, 70, "feature", "reply, triage …", size=11)
    o += group(160, 20, 640, 300, "spoke_client.Client")
    steps = [("cache", "exact match, free"), ("breaker", "skip a down model"), ("retry", "backoff + jitter"),
             ("playbook.llm", "any provider")]
    for i, (t, sub) in enumerate(steps):
        x = 180 + i * 155
        o += node(x, 120, 135, 70, t, sub, accent=i == 3, size=11)
        o += path([(x - 20, 155), (x, 155)])
    o += path([(135, 155), (160, 155)])
    o += note(247, 210, "hit: return at once", ACCENT, 9, weight=600)
    o += path([(557, 190), (557, 250), (640, 250)], muted=True, dashed=True)
    o += node(645, 225, 140, 50, "fallback model", size=10)
    o += note(560, 270, "retries used up", MUTED, 9)
    o += path([(780, 155), (840, 155)])
    o += node(840, 120, 145, 70, "main model", "smart", size=11)
    o += node(840, 245, 145, 60, "ledger", "one line per call", accent=True, size=11)
    o += path([(785, 275), (840, 275)], muted=True, dashed=True)
    o += note(247, 60, "every call, cached or not,", MUTED, 9)
    o += note(247, 78, "writes a ledger line", MUTED, 9)
    return o + "</svg>"


CH12 = [("bare", 86.3, 0.412, 300, 0.0, 300), ("retries", 100, 0.478, 347, 99.7, 1555),
        ("+ breaker", 100, 0.478, 347, 100, 360), ("+ cache", 100, 0.196, 142, 100, 360)]


@fig("fig12-2")
def f12_2():
    W, H = 1000, 330
    o = head(W, H)
    panels = [("SUCCEEDED, NORMAL DAY (%)", 1, 100, "{:.1f}"), ("COST FOR 300 REQUESTS ($)", 2, 0.5, "{:.3f}"),
              ("PROVIDER CALLS, MAIN MODEL DOWN", 5, 1600, "{:,}")]
    for k, (title, idx, mx, fmt) in enumerate(panels):
        x0 = 20 + k * 330
        o += text(x0, 22, title, 9, 600, MUTED, anchor="start", spacing="1")
        for i, row in enumerate(CH12):
            y = 45 + i * 52
            v = row[idx]
            o += text(x0 + 80, y + 15, row[0], 9.5, 600, INK, anchor="end")
            o += bar(x0 + 90, y, 160 * v / mx, 30, accent=row[0] == "+ cache" and k == 1 or
                     row[0] == "+ breaker" and k == 2, warn=(k == 0 and v < 90) or (k == 2 and v > 1000))
            o += text(x0 + 98 + 160 * v / mx, y + 15, fmt.format(v), 9, 600, INK, anchor="start")
    o += note(500, 275, "Simulated provider: 8% rate limits, 3% server errors, 2% timeouts. 60% of questions repeat.",
              MUTED, 9)
    o += note(500, 295, "With the main model down, retries alone hammer it 1,555 times; the breaker sends 360 calls.",
              MUTED, 9)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 13
@fig("fig13-1")
def f13_1():
    W, H = 1000, 360
    o = head(W, H)
    o += node(15, 60, 130, 70, "invoice text", "3 layouts", size=11)
    o += node(180, 60, 130, 70, "model", "JSON reply", accent=True, size=11)
    steps = [("parse", "find the JSON"), ("schema", "types, required"), ("checks", "sums, grounding")]
    for i, (t, sub) in enumerate(steps):
        x = 345 + i * 165
        o += node(x, 60, 135, 70, t, sub, size=11)
        o += path([(x - 35, 95), (x, 95)])
    o += path([(145, 95), (180, 95)])
    o += path([(810, 95), (850, 95)], accent=True)
    o += node(850, 60, 135, 70, "accept", "store the row", accent=True, size=11)
    o += path([(577, 130), (577, 200), (245, 200), (245, 130)], muted=True, dashed=True)
    o += note(411, 218, "errors go back as a message: “subtotal + tax = 1,349.34 but total is 1,358.34”",
              MUTED, 9)
    o += path([(742, 130), (742, 265), (850, 265)], muted=True, dashed=True)
    o += node(850, 235, 135, 60, "quarantine", "after 3 tries", size=10.5)
    o += note(400, 300, "Schema validity is necessary, not sufficient: 3 of 40 invoices passed the schema with a wrong",
              INK, 9.5)
    o += note(400, 322, "total or an invented PO number. The checks caught all 3.", INK, 9.5)
    return o + "</svg>"


@fig("fig13-2")
def f13_2():
    W, H = 1000, 380
    o = head(W, H)
    lanes = [("customer", 90), ("model", 330), ("your code", 570)]
    for name, x in lanes:
        o += node(x - 70, 15, 140, 36, name, accent=name == "your code", size=11)
        o += line(x, 51, x, 350, FAINT, 1.2, dashed=True)
    msgs = [(90, 330, 85, "“bike $1,999 by mail, ridden 12 miles”"),
            (330, 570, 140, "refund_quote(kind=bike, price=1999, returned_by=mail, miles=12)"),
            (570, 330, 205, "1940.0"),
            (330, 90, 270, "“REFUND: 1940.00”")]
    for x1, x2, y, label in msgs:
        o += path([(x1, y), (x2 + (-6 if x2 > x1 else 6), y)], accent=x2 == 570)
        o += text((x1 + x2) / 2, y - 14, label, 8.5, 500, INK)
    o += note(570, 235, "policy in 15 lines of Python", ACCENT, 9, weight=600)
    o += group(690, 70, 295, 250, "REFUND CASES, CHAPTER 9")
    for i, (s_, c) in enumerate([("middle model alone: 7 of 10", WARN), ("large model + thinking: 10 of 10", INK),
                                 ("  at 38x the cost, 16 s p95", MUTED), ("middle model + tool: 10 of 10", ACCENT),
                                 ("  two short calls, exact math", MUTED)]):
        o += text(710, 115 + i * 40, s_, 9.5, 600 if c in (WARN, ACCENT) else 500, c, anchor="start")
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 14
def _crops():
    import base64
    import io
    sys.path.insert(0, str(HERE.parent.parent / "chapters" / "ch14-multimodal" / "src"))
    from spoke_see.images import decode, prepare
    from spoke_see.screens import draw
    img, out = draw(1), []
    for e in (400, 800, 1568):
        b, t = prepare(img, e)
        im = decode(b)
        s_ = im.height / 2556
        crop = im.crop((0, int(240 * s_), int(1179 * s_), int(700 * s_))).resize((300, 117), 0)
        buf = io.BytesIO()
        crop.save(buf, format="PNG")
        out.append((e, t, im.size, base64.b64encode(buf.getvalue()).decode()))
    return out


@fig("fig14-1")
def f14_1():
    W, H = 1000, 330
    o = head(W, H)
    verdict = [("can't read it; asks for a sharper one", MUTED), ("“Error code 58”: a confident misread", WARN),
               ("“Error code 51”: right", ACCENT)]
    for k, (e, t, size, data) in enumerate(_crops()):
        x = 20 + k * 330
        o += text(x, 22, f"LONG EDGE {e} PX · {size[0]} × {size[1]}", 9, 600, MUTED, anchor="start", spacing="1")
        o += (f'<image x="{x}" y="40" width="300" height="117" href="data:image/png;base64,{data}" '
              f'style="image-rendering: pixelated"/>')
        o += f'<rect x="{x}" y="40" width="300" height="117" fill="none" stroke="{FAINT}"/>'
        o += text(x, 180, f"{t:,} tokens per image", 10, 600, INK, anchor="start")
        o += text(x, 205, verdict[k][0], 9.5, 600, verdict[k][1], anchor="start")
    o += note(500, 245, "The same screenshot after resizing, cropped and shown at one width so you can compare them.",
              MUTED, 9)
    o += note(500, 265, "The small grey line is 26 px tall on the phone; at a 400 px long edge it is 4 px.",
              MUTED, 9)
    o += note(500, 300, "The lab’s simulated model: under 9 px after resizing it may misread; under 6 px it cannot read.",
              INK, 9.5, weight=600)
    return o + "</svg>"


@fig("fig14-2")
def f14_2():
    W, H = 1000, 340
    o = head(W, H)
    rows = [(400, 3, 8, 9, 99), (800, 11, 9, 0, 394), (1568, 20, 0, 0, 1512)]
    o += text(20, 22, "20 SCREENSHOT QUESTIONS", 9, 600, MUTED, anchor="start", spacing="1")
    for i, (e, r, w, u, t) in enumerate(rows):
        y = 45 + i * 60
        o += text(110, y + 16, f"{e} px", 10, 600, INK, anchor="end")
        x = 125
        for n, kind in ((r, "right"), (w, "misread"), (u, "asked")):
            wd = n * 16
            if n:
                o += bar(x, y, wd, 32, accent=kind == "right", warn=kind == "misread",
                         hatch=kind == "asked")
            x += wd
        o += text(x + 10, y + 16, f"{t:,} tokens", 9, 500, MUTED, anchor="start")
    o += text(125, 245, "right", 9, 600, ACCENT, anchor="start") + text(185, 245, "misread", 9, 600, WARN,
                                                                         anchor="start")
    o += text(260, 245, "asked for a sharper image", 9, 600, MUTED, anchor="start")
    o += group(560, 30, 425, 270, "PDF ROUTING")
    for i, (name, path_, tk) in enumerate([("born-digital invoice", "text layer", 31),
                                           ("scanned invoice", "page image", 1534)]):
        y = 80 + i * 100
        o += node(580, y, 150, 56, name, size=10)
        o += path([(730, y + 28), (770, y + 28)], accent=i == 0)
        o += node(775, y, 190, 56, f"{path_}", f"{tk:,} tokens", accent=i == 0, size=10.5)
    o += note(772, 280, "check for text first; send pixels only when you must", INK, 9, weight=600)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 15
MEM = [("3B", [3.4, 5.1, 8.5]), ("8B", [6.1, 10.3, 18.7]), ("14B", [10.2, 18.0, 33.5]),
       ("32B", [20.2, 37.4, 71.8]), ("70B", [40.5, 77.6, 151.7])]


@fig("fig15-1")
def f15_1():
    W, H = 1000, 360
    o = head(W, H)
    x0, y0, w, h = 80, 30, 600, 260
    o += axes(x0, y0, w, h, "", "memory needed, GB (8k context)")
    Y = lambda v: y0 + h - min(v, 100) / 100 * h  # noqa: E731
    for v in (0, 25, 50, 75, 100):
        o += line(x0, Y(v), x0 + w, Y(v), GRID) + text(x0 - 8, Y(v), str(v), 8.5, 500, MUTED, anchor="end")
    for gb, label in ((16, "16 GB laptop GPU or Mac"), (24, "24 GB card"), (80, "80 GB data-center GPU")):
        o += line(x0, Y(gb), x0 + w, Y(gb), WARN if gb == 16 else MUTED, 1.2, dashed=True)
        o += text(x0 + w + 6, Y(gb), label, 8.5, 600, WARN if gb == 16 else MUTED, anchor="start")
    for i, (name, vals) in enumerate(MEM):
        gx = x0 + 25 + i * 115
        for j, v in enumerate(vals):
            x = gx + j * 26
            hh = Y(0) - Y(v)
            o += bar(x, Y(v), 22, hh, accent=j == 0)
            if v > 100:
                o += text(x + 11, Y(100) + 10, "152", 8, 700, WARN)
        o += text(gx + 37, y0 + h + 14, name, 10, 600, INK)
    o += text(x0 + 10, y0 + h + 40, "bars: 4-bit, 8-bit, 16-bit weights; 4-bit in blue", 9, 500, MUTED,
              anchor="start")
    return o + "</svg>"


@fig("fig15-2")
def f15_2():
    W, H = 1000, 370
    o = head(W, H)
    o += node(20, 40, 150, 60, "Spoke code", "unchanged", size=11)
    o += node(220, 40, 160, 60, "playbook.llm", "one interface", accent=True, size=11)
    o += path([(170, 70), (220, 70)])
    for i, (t, sub) in enumerate([("LiteLLM", "cloud providers"), ("LocalBackend", "OpenAI-compatible HTTP"),
                                  ("FakeLLM", "tests, offline")]):
        y = 10 + i * 75
        o += path([(380, 70), (410, 70), (410, y + 28), (440, y + 28)], muted=i != 1)
        o += node(445, y, 175, 56, t, sub, accent=i == 1, size=10.5)
    o += node(660, 85, 140, 56, "Ollama · llama.cpp", "vLLM · LM Studio", size=10)
    o += path([(620, 113), (660, 113)], accent=True)
    o += group(20, 240, 965, 120, "WHEN LOCAL PAYS: SPOKE'S TRIAGE")
    for i, (s_, c) in enumerate([("Haiku 5.5: $1.20 a month for 200,000 messages", INK),
                                 ("a $150-a-month box breaks even at 2.5 million tasks a month", WARN),
                                 ("run locally for privacy, offline use or control, not for savings at this size",
                                  ACCENT)]):
        o += text(40, 280 + i * 26, s_, 9.5, 600 if c != INK else 500, c, anchor="start")
    return o + "</svg>"


# ---------------------------------------------------------------- Part opener
@fig("open")
def f_open():
    W, H = 760, 150
    o = head(W, H).replace(f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>', "")
    steps = ["Tokens", "Choose", "Prompt", "Context", "Client", "Schema", "Images", "Local"]
    for i, s in enumerate(steps):
        x = 4 + i * 95
        o += node(x, 44, 80, 52, s, accent=True, size=11)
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
