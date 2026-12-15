"""Part VI figures, drawn in the book's line-art style (see linekit.py).

    python book/figures/part6_figs.py      # writes book/figures/part6/*.svg
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from linekit import *          # noqa: E402,F403

OUT = HERE / "part6"
FIGS = {}


def fig(name):
    def deco(f):
        FIGS[name] = f
        return f
    return deco


def diamond(cx, cy, w, h, label, accent=False):
    s = ACCENT if accent else INK
    pts = f"{cx},{cy-h/2} {cx+w/2},{cy} {cx},{cy+h/2} {cx-w/2},{cy}"
    return (f'<polygon points="{pts}" fill="#fff" stroke="{s}" stroke-width="1.4"/>'
            + text(cx, cy + 1, label, 9.5, 600, INK))


def note(x, y, s, color=MUTED, size=9.5, anchor="middle", weight=500):
    return text(x, y, s, size, weight, color, anchor=anchor)


def bar(x, y, w, h, accent=False, warn=False, hatch=False):
    fill = "url(#hatch)" if hatch else (ACCENT_BG if accent else ("#FFF4EC" if warn else "#FFFFFF"))
    stroke = ACCENT if accent else (WARN if warn else INK)
    return f'<rect x="{x}" y="{y}" width="{max(w, 0)}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="1.3"/>'


def line(x1, y1, x2, y2, color=FAINT, width=1, dashed=False):
    da = ' stroke-dasharray="4 3"' if dashed else ""
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{width}"{da}/>'


def poly(points, color=ACCENT, width=2.2, dashed=False):
    da = ' stroke-dasharray="6 4"' if dashed else ""
    pts = " ".join(f"{x},{y}" for x, y in points)
    return f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linejoin="round"{da}/>'


def dot(x, y, r=4.5, fill=ACCENT):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/>'


def hbars(x0, y0, rows, scale, h=24, gap=10, label_w=150, fmt="{}", top=0, warn_rows=()):
    """Horizontal bars: rows of (label, value). The first `top` are accented."""
    o = ""
    for i, (lab, v) in enumerate(rows):
        y = y0 + i * (h + gap)
        o += text(x0 + label_w - 10, y + h / 2, lab, 10, 500, INK, anchor="end")
        o += bar(x0 + label_w, y, v * scale, h, accent=i < top, warn=i in warn_rows)
        o += text(x0 + label_w + v * scale + 8, y + h / 2, fmt.format(v), 9.5, 600, INK, anchor="start")
    return o


# ---------------------------------------------------------------- Chapter 38
# ---------------------------------------------------------------- Chapter 52
@fig("fig52-1")
def f52_1():
    W, H = 1000, 430
    o = head(W, H)
    o += note(80, 30, "TEXT", MUTED, 9, weight=700)
    o += node(20, 45, 120, 54, "“Orders over”", size=10.5)
    o += path([(140, 72), (170, 72)])
    o += node(175, 45, 120, 54, "BPE tokens", "Listing 52.1", size=11)
    o += path([(295, 72), (325, 72)])
    o += node(330, 45, 150, 54, "embed + position", "wte[id] + wpe[t]", size=11)
    o += path([(405, 99), (405, 130)])
    o += group(250, 130, 500, 200, "TRANSFORMER BLOCK ×2 · LISTING 52.2")
    o += line(300, 160, 300, 315, ACCENT, 3)
    o += note(300, 322, "residual stream", ACCENT, 9, weight=600)
    o += node(340, 160, 120, 46, "layer norm", size=10.5)
    o += node(490, 160, 170, 46, "attention", "causal: past only", accent=True, size=11)
    o += path([(300, 183), (340, 183)], muted=True) + path([(460, 183), (490, 183)])
    o += path([(660, 183), (700, 183), (700, 215), (310, 215)], accent=True)
    o += tag(560, 228, "adds to the stream", ACCENT, 8.5)
    o += node(340, 250, 120, 46, "layer norm", size=10.5)
    o += node(490, 250, 170, 46, "MLP", "64 → 256 → 64", size=11)
    o += path([(300, 273), (340, 273)], muted=True) + path([(460, 273), (490, 273)])
    o += path([(660, 273), (700, 273), (700, 305), (310, 305)], accent=True)
    o += path([(405, 330), (405, 355)])
    o += node(330, 355, 150, 50, "final norm", size=11)
    o += path([(480, 380), (520, 380)])
    o += node(525, 355, 180, 50, "× wteᵀ (tied head)", size=11)
    o += path([(705, 380), (745, 380)])
    o += node(750, 350, 220, 60, "512 scores", "next-token probabilities", accent=True, size=11)
    o += note(870, 160, "136,448 parameters", INK, 10, weight=600)
    o += note(870, 182, "d = 64 · 4 heads · ctx 64", MUTED, 9)
    o += note(870, 204, "trains in 41 s on one CPU core", MUTED, 9)
    o += note(615, 418, "reuses the embedding table", MUTED, 8.5)
    return o + "</svg>"


@fig("fig52-2")
def f52_2():
    W, H = 1000, 360
    o = head(W, H)
    x0, y0, w, h = 70, 40, 470, 250
    X = lambda s: x0 + s / 1500 * w  # noqa: E731
    Y = lambda v: y0 + h - (v - 0.4) / (6.4 - 0.4) * h  # noqa: E731
    for v in (1, 2, 3, 4, 5, 6):
        o += line(x0, Y(v), x0 + w, Y(v)) + text(x0 - 10, Y(v), str(v), 9, 500, MUTED, anchor="end")
    o += line(x0, y0 + h, x0 + w, y0 + h, INK, 1.2) + line(x0, y0, x0, y0 + h, INK, 1.2)
    for s in (0, 500, 1000, 1500):
        o += text(X(s), y0 + h + 16, str(s), 9, 500, MUTED)
    train = [(0, 6.255), (100, 3.746), (200, 3.017), (300, 2.641), (400, 2.249), (500, 2.127), (600, 1.774),
             (700, 1.509), (800, 1.066), (900, 0.906), (1000, 0.686), (1100, 0.619), (1200, 0.557),
             (1300, 0.457), (1400, 0.485), (1499, 0.467)]
    held = [(0, 6.246), (100, 3.788), (200, 3.185), (300, 3.012), (400, 2.927), (500, 2.948), (600, 3.010),
            (700, 3.113), (800, 3.195), (900, 3.341), (1000, 3.479), (1100, 3.593), (1200, 3.652),
            (1300, 3.686), (1400, 3.696), (1499, 3.701)]
    o += poly([(X(s), Y(v)) for s, v in train], MUTED, 1.8)
    o += poly([(X(s), Y(v)) for s, v in held], ACCENT, 2.4)
    o += dot(X(400), Y(2.927)) + tag(X(640), Y(2.55), "best held-out: step 400", ACCENT, 9)
    o += tag(X(1150), Y(0.9), "train: memorizing", MUTED, 9)
    o += tag(X(1150), Y(3.95), "held-out: getting worse", ACCENT, 9)
    o += text(x0 + w / 2, y0 + h + 40, "training step (1,500-step run)", 10, 600, INK)
    o += text(x0, 22, "LOSS (LOWER IS BETTER) · 17K TRAINING TOKENS", 9, 600, MUTED, anchor="start", spacing="1")
    o += text(610, 22, "BEST HELD-OUT LOSS BY MODEL SIZE", 9, 600, MUTED, anchor="start", spacing="1")
    rows = [("136K params", 2.927), ("390K params", 2.957), ("865K params", 2.977)]
    for i, (lab, v) in enumerate(rows):
        y = 48 + i * 40
        o += text(720, y + 12, lab, 10, 500, INK, anchor="end")
        o += bar(730, y, (v - 2.5) * 400, 24, accent=i == 0)
        o += text(730 + (v - 2.5) * 400 + 8, y + 12, f"{v:.2f}", 9.5, 600, INK, anchor="start")
    o += note(800, 190, "6x the parameters, no better:", INK, 9.5, weight=600)
    o += note(800, 208, "the data is the limit, not the model", INK, 9.5, weight=600)
    o += note(800, 236, "(axis starts at 2.5)", MUTED, 8.5)
    return o + "</svg>"


@fig("fig52-3")
def f52_3():
    W, H = 1000, 330
    o = head(W, H)
    o += group(15, 15, 970, 300, "PART VI · SPOKE'S OWN MODELS, CHAPTER BY CHAPTER")
    o += store(35, 130, 130, 70, "help pages", "17K tokens")
    o += path([(165, 165), (195, 165)])
    o += node(200, 130, 140, 70, "SpokeGPT", "Ch. 52 · base", accent=True, size=12)
    o += path([(340, 165), (370, 165)], accent=True)
    o += node(375, 130, 135, 70, "router", "Ch. 53 · fine-tune", size=11)
    o += path([(510, 165), (540, 165)])
    o += node(545, 130, 135, 70, "corrected", "Ch. 55 · DPO, GRPO", size=11)
    o += path([(442, 130), (442, 70), (640, 70)])
    o += node(645, 50, 150, 40, "Ch. 56 better data", size=10, dashed=True)
    o += path([(795, 70), (812, 70), (812, 130)])
    o += node(715, 130, 125, 70, "student", "Ch. 57 · distill", size=11)
    o += path([(840, 150), (870, 150)]) + node(875, 125, 95, 44, "browser", "Ch. 62", size=10)
    o += path([(840, 185), (870, 185), (870, 215)]) + node(845, 215, 125, 44, "registry", "Ch. 59", size=10)
    o += path([(270, 200), (270, 240)])
    o += node(195, 240, 150, 48, "search embedder", "Ch. 54 · from base", size=10.5)
    o += node(375, 240, 135, 48, "sees photos", "Ch. 61 · from base", size=10.5)
    o += node(545, 240, 135, 48, "fast serving", "Ch. 58 · base", size=10.5)
    o += node(715, 240, 125, 48, "inside view", "Ch. 63 · router", size=10.5)
    o += note(100, 260, "Ch. 60: what GPUs", MUTED, 9, weight=600)
    o += note(100, 276, "this would need at scale", MUTED, 9, weight=600)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 53
@fig("fig53-1")
def f53_1():
    W, H = 1000, 330
    o = head(W, H)
    o += node(30, 135, 90, 56, "x", "64 numbers", size=12)
    o += path([(120, 163), (170, 163), (170, 85), (240, 85)])
    o += path([(170, 163), (170, 245), (240, 245)], accent=True)
    o += node(245, 50, 230, 70, "W (frozen)", "64 × 64 = 4,096 weights", size=12)
    o += note(360, 136, "QLoRA: stored in 4 bits, 8x smaller", MUTED, 9)
    o += node(245, 215, 105, 60, "A", "64 × 4", accent=True, size=12)
    o += path([(350, 245), (375, 245)], accent=True)
    o += node(380, 215, 95, 60, "B", "4 × 64", accent=True, size=12)
    o += note(360, 292, "512 trainable · B starts at 0", ACCENT, 9, weight=600)
    o += path([(475, 85), (560, 85), (560, 150)])
    o += path([(475, 245), (560, 245), (560, 176)], accent=True)
    o += tag(520, 228, "× α / r", ACCENT, 9)
    o += f'<circle cx="560" cy="163" r="13" fill="#fff" stroke="{INK}" stroke-width="1.4"/>' + text(560, 164, "+", 13, 600)
    o += path([(573, 163), (625, 163)])
    o += node(630, 135, 100, 56, "y", size=12)
    o += group(760, 40, 220, 250, "AFTER TRAINING")
    o += note(870, 90, "merge: W ← W + A·B·α/r", INK, 9.5, weight=600)
    o += note(870, 115, "same outputs, no extra cost", MUTED, 9)
    o += line(780, 145, 960, 145)
    o += note(870, 175, "or keep A, B separate:", INK, 9.5, weight=600)
    o += note(870, 200, "one 46 KB adapter per task,", MUTED, 9)
    o += note(870, 220, "one shared base model", MUTED, 9)
    return o + "</svg>"


@fig("fig53-2")
def f53_2():
    W, H = 1000, 360
    o = head(W, H)
    rows = [("prompted base", 8.5, 8.8, 2.845), ("full fine-tune", 100, 53.5, 8.941),
            ("LoRA (q, v)", 72.5, 31.5, 4.378), ("LoRA (all)", 99.2, 37.8, 5.554), ("QLoRA (all)", 99.0, 39.0, 5.619)]
    o += text(20, 22, "ROUTER ACCURACY: SEEN WORDING VS NEW WORDING", 9, 600, MUTED, anchor="start", spacing="1")
    x0, sc = 160, 3.2
    for i, (lab, a, b, _) in enumerate(rows):
        y = 45 + i * 58
        o += text(x0 - 10, y + 22, lab, 10, 600, INK, anchor="end")
        o += bar(x0, y, a * sc, 20) + text(x0 + a * sc + 6, y + 10, f"{a:.0f}%" if a >= 10 else f"{a:.1f}%", 9, 500, MUTED, anchor="start")
        o += bar(x0, y + 22, b * sc, 20, accent=True) + text(x0 + b * sc + 6, y + 32, f"{b:.1f}%", 9, 700, ACCENT, anchor="start")
    o += line(x0 + 12.5 * sc, 38, x0 + 12.5 * sc, 330, WARN, 1, dashed=True)
    o += note(x0 + 12.5 * sc, 340, "chance 12.5%", WARN, 8.5)
    o += bar(600, 32, 14, 12) + note(620, 38, "seen", MUTED, 8.5, anchor="start")
    o += bar(660, 32, 14, 12, accent=True) + note(680, 38, "new wording", ACCENT, 8.5, anchor="start")
    o += text(760, 75, "WHAT IT FORGOT", 9, 600, MUTED, anchor="start", spacing="1")
    o += note(760, 95, "held-out loss on help pages", MUTED, 8.5, anchor="start")
    for i, (lab, _, _, l) in enumerate(rows):
        y = 110 + i * 40
        o += text(860, y + 10, lab, 9, 500, INK, anchor="end")
        o += bar(868, y, l * 12, 20, warn=l > 6.24) + text(868 + l * 12 + 4, y + 10, f"{l:.1f}", 8.5, 600, INK, anchor="start")
    o += note(870, 320, "6.2 = guessing", WARN, 8.5)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 54
@fig("fig54-1")
def f54_1():
    W, H = 1000, 370
    o = head(W, H)
    qs = ["send back a saddle", "brakes squeal", "pay in 4 parts", "charger blinks red"]
    ds = ["returns", "brakes", "financing", "battery care"]
    hard = ["exchanges", "service menu", "gift cards", "e-bike classes"]
    x0, y0, cw, ch = 250, 80, 82, 52
    o += text(x0 + 2 * cw, 30, "POSITIVE CHUNKS (ONE PER DOC)", 9, 600, MUTED, spacing="1")
    o += text(x0 + 4 * cw + 2 * cw, 30, "HARD NEGATIVES", 9, 600, WARN, spacing="1")
    for j, d in enumerate(ds + hard):
        o += text(x0 + j * cw + cw / 2, 58, d, 8.5, 500, INK if j < 4 else WARN)
    for i, q in enumerate(qs):
        y = y0 + i * ch
        o += text(x0 - 12, y + ch / 2, q, 10, 600, INK, anchor="end")
        for j in range(8):
            x = x0 + j * cw
            if i == j:
                o += f'<rect x="{x+3}" y="{y+3}" width="{cw-6}" height="{ch-6}" rx="4" fill="{ACCENT_BG}" stroke="{ACCENT}" stroke-width="2"/>'
                o += text(x + cw / 2, y + ch / 2, "pull ↑", 9, 700, ACCENT)
            elif j == i + 4:
                o += f'<rect x="{x+3}" y="{y+3}" width="{cw-6}" height="{ch-6}" rx="4" fill="#FFF4EC" stroke="{WARN}" stroke-width="1.4"/>'
                o += text(x + cw / 2, y + ch / 2, "push ↓", 9, 700, WARN)
            else:
                o += f'<rect x="{x+3}" y="{y+3}" width="{cw-6}" height="{ch-6}" rx="4" fill="#fff" stroke="{FAINT}" stroke-width="1"/>'
                o += text(x + cw / 2, y + ch / 2, "push", 8.5, 500, MUTED)
    o += line(x0 + 4 * cw, y0 - 10, x0 + 4 * cw, y0 + 4 * ch + 6, INK, 1.2, dashed=True)
    o += note(x0 + 2 * cw, y0 + 4 * ch + 22, "the other queries' docs are free negatives", MUTED, 9)
    o += note(x0 + 6 * cw, y0 + 4 * ch + 22, "near misses the untuned model ranked high", WARN, 9)
    o += note(120, 350, "each row is a 1-in-8 quiz: softmax over the similarities, cross-entropy on the right column", INK, 9.5, anchor="start", weight=600)
    return o + "</svg>"


@fig("fig54-2")
def f54_2():
    W, H = 1000, 330
    o = head(W, H)
    o += text(20, 22, "TOP-3 RECALL ON 50 LABELED CUSTOMER QUESTIONS (CH. 16)", 9, 600, MUTED, anchor="start", spacing="1")
    rows = [("BM25 keyword search", 88), ("LSA (Ch. 16)", 86), ("LSA + query adapter", 86),
            ("hybrid: tuned + BM25", 60), ("SpokeGPT tuned, in-batch", 40), ("tuned + hard negatives", 30),
            ("SpokeGPT untuned", 26)]
    o += hbars(20, 45, rows, 4.6, h=26, gap=11, label_w=230, fmt="{}%", top=0, warn_rows=(3,))
    o += group(730, 45, 250, 250, "WHAT THE ROWS SAY")
    o += note(855, 90, "tuning SpokeGPT: 26% → 40%", ACCENT, 9.5, weight=600)
    o += note(855, 110, "the method works", MUTED, 9)
    o += note(855, 150, "keyword search: 88%", INK, 9.5, weight=600)
    o += note(855, 170, "a weak base stays weak", MUTED, 9)
    o += note(855, 210, "fusing in the weak one", WARN, 9.5, weight=600)
    o += note(855, 230, "drags BM25 down to 60%", WARN, 9.5, weight=600)
    o += note(855, 262, "measure the baseline first", MUTED, 9)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 55
@fig("fig55-1")
def f55_1():
    W, H = 1000, 380
    o = head(W, H)
    o += group(15, 15, 970, 165, "DPO · LEARN FROM PAIRS")
    o += node(35, 60, 170, 90, "staff correction", "ticket · right · wrong", size=11)
    o += path([(205, 105), (240, 105)])
    o += node(245, 45, 170, 52, "policy", "log p(right), log p(wrong)", accent=True, size=11)
    o += node(245, 112, 170, 52, "frozen reference", "same, never updated", size=11)
    o += path([(415, 71), (455, 71), (455, 95)], accent=True) + path([(415, 138), (455, 138), (455, 115)])
    o += node(460, 78, 200, 54, "margin", "how much more we now prefer right", size=11)
    o += path([(660, 105), (700, 105)])
    o += node(705, 78, 260, 54, "loss = −log σ(β · margin)", "β: how far it may move", accent=True, size=11)
    o += group(15, 195, 970, 170, "GRPO · LEARN FROM A CHECKER")
    o += node(35, 245, 130, 70, "ticket", size=12)
    o += path([(165, 280), (200, 280)])
    o += node(205, 235, 170, 90, "sample 8 answers", "from the policy", accent=True, size=11)
    o += path([(375, 280), (410, 280)])
    o += node(415, 235, 160, 90, "checker", "1 if right, else 0", size=11)
    o += path([(575, 280), (610, 280)])
    o += node(615, 235, 160, 90, "advantage", "reward − group mean", size=11)
    o += path([(775, 280), (810, 280)])
    o += node(815, 235, 150, 90, "update", "+ KL to reference", accent=True, size=11)
    o += note(495, 345, "all 8 right or all 8 wrong: no signal, skip", WARN, 9, weight=600)
    return o + "</svg>"


@fig("fig55-2")
def f55_2():
    W, H = 1000, 350
    o = head(W, H)
    rows = [("router as shipped", 51.0, 53.5, 71), ("SFT on the fixes", 88.2, 39.5, 72), ("DPO, β 0.1", 78.8, 42.8, 73),
            ("GRPO, checks correct", 65.5, 39.8, 84), ("GRPO, checks format", 44.2, 34.8, 96)]
    o += text(20, 22, "ACCURACY ON CORRECTED WORDING VS WORDING NOBODY CORRECTED", 9, 600, MUTED, anchor="start", spacing="1")
    x0, sc = 190, 3.6
    for i, (lab, a, b, v) in enumerate(rows):
        y = 45 + i * 58
        o += text(x0 - 10, y + 22, lab, 10, 600, INK, anchor="end")
        o += bar(x0, y, a * sc, 20, accent=True) + text(x0 + a * sc + 6, y + 10, f"{a:.0f}%", 9, 700, ACCENT, anchor="start")
        o += bar(x0, y + 22, b * sc, 20, warn=True) + text(x0 + b * sc + 6, y + 32, f"{b:.0f}%", 9, 600, WARN, anchor="start")
    o += bar(560, 30, 14, 12, accent=True) + note(580, 36, "corrected wording", ACCENT, 8.5, anchor="start")
    o += bar(560, 50, 14, 12, warn=True) + note(580, 56, "never-corrected wording", WARN, 8.5, anchor="start")
    o += group(720, 80, 260, 240, "REWARD HACKING")
    o += note(850, 120, "reward checks only the format", INK, 9.5, weight=600)
    o += note(850, 150, "reward: 74% → 100%", OK, 10, weight=700)
    o += note(850, 175, "accuracy: 51% → 44%", WARN, 10, weight=700)
    o += note(850, 215, "the model learned to say", MUTED, 9)
    o += note(850, 233, "an intent, any intent", MUTED, 9)
    o += note(850, 275, "a checker gets exactly", INK, 9.5, weight=600)
    o += note(850, 293, "what it asks for", INK, 9.5, weight=600)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 56
@fig("fig56-1")
def f56_1():
    W, H = 1000, 300
    o = head(W, H)
    o += node(15, 110, 130, 76, "tickets", "1,600 labeled", size=11)
    o += path([(145, 148), (175, 148)])
    o += node(180, 110, 140, 76, "+ rewrites", "1,600 synthetic", accent=True, size=11)
    o += path([(320, 148), (350, 148)])
    o += node(355, 110, 150, 76, "near-dup filter", "MinHash + LSH", accent=True, size=11)
    o += note(430, 205, "3,200 → 1,237", INK, 10, weight=700)
    o += note(430, 223, "61% were near-copies", MUTED, 9)
    o += path([(505, 148), (535, 148)])
    o += node(540, 110, 150, 76, "5-gram filter", "vs the test set", accent=True, size=11)
    o += note(615, 205, "caught 189 of 200 leaks", INK, 10, weight=700)
    o += path([(690, 148), (720, 148)])
    o += node(725, 110, 140, 76, "fuzzy filter", "character 4-grams", accent=True, size=11)
    o += note(795, 205, "caught the last 11", INK, 10, weight=700)
    o += note(795, 223, "(typos broke the 5-grams)", MUTED, 9)
    o += path([(865, 148), (895, 148)])
    o += node(900, 110, 85, 76, "train", "1,211", size=11)
    o += node(470, 25, 180, 44, "200 leaked test tickets", size=10, dashed=True)
    o += path([(560, 69), (560, 108)], muted=True, dashed=True)
    o += note(500, 270, "every filter is measured: how many it removed, and how many of those it should have", OK, 9.5, weight=600)
    return o + "</svg>"


@fig("fig56-2")
def f56_2():
    W, H = 1000, 320
    o = head(W, H)
    o += text(20, 22, "ROUTER ACCURACY ON NEW WORDING, SAME TRAINING STEPS", 9, 600, MUTED, anchor="start", spacing="1")
    rows = [("original (Ch. 53)", 53.5), ("+ synthetic rewrites", 45.0), ("+ near-duplicates removed", 53.8),
            ("+ leaked test wording", 99.2), ("+ 5-gram decontamination", 68.5), ("+ fuzzy match too", 56.5)]
    o += hbars(20, 45, rows, 5.0, h=28, gap=12, label_w=230, fmt="{}%", warn_rows=(3, 4))
    o += line(250 + 53.5 * 5, 38, 250 + 53.5 * 5, 285, INK, 1, dashed=True)
    o += note(250 + 53.5 * 5, 300, "honest baseline", MUTED, 8.5)
    o += note(870, 180, "inflated by leaked", WARN, 9.5, weight=600)
    o += note(870, 198, "test wording", WARN, 9.5, weight=600)
    return o + "</svg>"


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    only = sys.argv[1:]
    import xml.etree.ElementTree as ET
    for name, f in FIGS.items():
        if not only or any(name.startswith(p) for p in only):
            svg = f()
            ET.fromstring(svg)                      # fail fast on unescaped < or &
            (OUT / f"{name}.svg").write_text(svg)
    print(len(FIGS), "figures")
