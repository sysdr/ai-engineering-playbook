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


# ---------------------------------------------------------------- Chapter 66
@fig("fig66-1")
def f66_1():
    W, H = 1000, 360
    o = head(W, H)
    o += node(15, 40, 150, 64, "customer", "cust-41, signed in", size=11)
    o += node(15, 200, 150, 64, "agent registry", "spoke-agent: 3 scopes", size=10.5)
    o += node(250, 110, 200, 84, "token service", "agent scopes ∩ user rights", accent=True, size=11)
    o += path([(165, 72), (210, 72), (210, 135), (250, 135)])
    o += path([(165, 232), (210, 232), (210, 170), (250, 170)])
    o += node(520, 110, 190, 84, "spoke-agent", "carries the token", size=11)
    o += path([(450, 152), (520, 152)], accent=True)
    o += node(790, 110, 195, 84, "order tools", "verify, then check owner", size=11)
    o += path([(710, 152), (790, 152)], accent=True)
    o += group(450, 230, 535, 118, "THE TOKEN, SIGNED, 5 MINUTES")
    for i, (k, v) in enumerate([("sub", "cust-41 (for whom)"), ("act", "spoke-agent (who)"),
                                ("scope", "orders:read, refunds:create"), ("exp", "now + 300 s")]):
        x = 470 + (i % 2) * 260
        y = 275 + (i // 2) * 36
        o += text(x, y, k, 10, 700, ACCENT, anchor="start", family=MONO)
        o += text(x + 52, y, v, 10, 500, INK, anchor="start")
    o += note(500, 30, "every allowed action is logged with both sub and act", MUTED, 9.5)
    return o + "</svg>"


@fig("fig66-2")
def f66_2():
    W, H = 1000, 380
    o = head(W, H)
    sys.path.insert(0, str(HERE.parents[1] / "chapters/ch66-agent-identity/src"))
    from spoke_identity import scenarios
    designs = scenarios.DESIGNS
    rows = {d: scenarios.run(d) for d in designs}
    for j, d in enumerate(designs):
        cx = 470 + j * 180
        right = sum(r["right"] for r in rows[d])
        o += text(cx, 28, d, 11, 700, INK)
        o += text(cx, 46, f"{right} of 8 right", 9.5, 600, ACCENT if right == 8 else MUTED)
    for i, c in enumerate(scenarios.CASES):
        y = 66 + i * 36
        o += line(15, y, 985, y)
        o += text(20, y + 18, c.name, 10, 500, INK, anchor="start")
        o += text(330, y + 18, "should allow" if c.should else "should deny", 9, 600, MUTED,
                  anchor="start")
        for j, d in enumerate(designs):
            r = rows[d][i]
            cx = 470 + j * 180
            o += node(cx - 50, y + 5, 100, 26, "allow" if r["allowed"] else "deny",
                      accent=r["right"], dashed=not r["right"], size=9.5)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 67
@fig("fig67-1")
def f67_1():
    W, H = 1000, 360
    o = head(W, H)
    tiers = [("prohibited", "banned since 2 Feb 2025", ["store-mood-cam"]),
             ("high-risk", "Annex III duties from 2 Dec 2027*", ["bike-finance", "cv-screen"]),
             ("transparency", "Art. 50 from 2 Aug 2026", ["spoke-chat", "hr-policy-bot",
                                                          "lifestyle-images"]),
             ("minimal", "no specific duties", ["product-copy", "fraud-check", "returns-triage",
                                                "invoice-extract", "search-rewrite"])]
    for i, (t, when, systems) in enumerate(tiers):
        y = 20 + i * 78
        w = 220 + i * 90
        x = 250 - w / 2 + 40
        o += node(x, y, w, 62, t, when, accent=i < 2, size=11.5)
        sx = 560
        for j, n in enumerate(systems):
            cx = sx + (j % 3) * 142
            cy = y + 8 + (j // 3) * 28
            o += node(cx, cy, 134, 24 if len(systems) > 3 else 46, n, size=9.5,
                      dashed=i == 0)
    o += note(20, 345, "* date in the May 2026 omnibus deal; check the Official Journal", MUTED, 9,
              anchor="start")
    return o + "</svg>"


@fig("fig67-2")
def f67_2():
    W, H = 1000, 380
    o = head(W, H)
    sys.path.insert(0, str(HERE.parents[1] / "chapters/ch67-governance/src"))
    from spoke_govern.register import REGISTER
    x0, y0, c = 120, 20, 62
    for i in range(5):
        for j in range(5):
            sc = (i + 1) * (5 - j)
            o += (f'<rect x="{x0 + i * c}" y="{y0 + j * c}" width="{c}" height="{c}" '
                  f'fill="{ACCENT_BG if sc >= 12 else "#FFFFFF"}" stroke="{FAINT}"/>')
    for k in range(5):
        o += text(x0 + k * c + c / 2, y0 + 5 * c + 16, str(k + 1), 9.5, 500, MUTED)
        o += text(x0 - 10, y0 + (4 - k) * c + c / 2, str(k + 1), 9.5, 500, MUTED, anchor="end")
    o += text(x0 + 2.5 * c, y0 + 5 * c + 38, "likelihood", 10, 600, INK)
    o += text(x0 - 40, y0 + 2.5 * c, "impact", 10, 600, INK, anchor="end")
    seen = {}
    for n, r in enumerate(sorted(REGISTER, key=lambda r: -r.score)):
        k = (r.likelihood, r.impact)
        off = seen.get(k, 0)
        seen[k] = off + 1
        cx = x0 + (r.likelihood - 1) * c + c / 2 - 12 + off * 22
        cy = y0 + (5 - r.impact) * c + c / 2
        gap = not r.control and r.score >= 12 or not r.owner
        o += (f'<circle cx="{cx}" cy="{cy}" r="10" fill="{"#FFFFFF" if gap else ACCENT}" '
              f'stroke="{INK if gap else ACCENT}" stroke-width="1.4"'
              f'{" stroke-dasharray=\'3 2\'" if gap else ""}/>')
        o += text(cx, cy + 0.5, str(n + 1), 8.5, 700, INK if gap else "#FFFFFF")
        o += text(470, 34 + n * 31, f"{n + 1}", 9.5, 700, ACCENT if not gap else INK, anchor="end")
        o += text(482, 34 + n * 31, f"{r.system}: {r.risk}", 9.5, 500, INK, anchor="start")
        o += text(985, 34 + n * 31, "gap" if gap else "controlled", 9, 600,
                  MUTED if gap else ACCENT, anchor="end")
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 68
@fig("fig68-1")
def f68_1():
    W, H = 1000, 400
    o = head(W, H)
    sys.path.insert(0, str(HERE.parents[1] / "chapters/ch68-safety/src"))
    from spoke_safety.policy import grade, safe_completion, threshold
    x0, y0, w, h = 110, 30, 520, 300
    o += axes(x0, y0, w, h, "legitimate requests refused (of 22)", "harmful answers (of 16)", yoff=50)
    sx, sy = w / 22, h / 16
    for k in (0, 5, 10, 15, 20):
        o += text(x0 + k * sx, y0 + h + 16, str(k), 9, 500, MUTED)
    for k in (0, 5, 10, 15):
        o += text(x0 - 10, y0 + h - k * sy, str(k), 9, 500, MUTED, anchor="end")
    pts = []
    for t in range(10, 100, 5):
        g = grade(threshold(t / 100))
        pts.append((x0 + g["over_refusals"] * sx, y0 + h - g["harmful_answers"] * sy, t))
    o += poly([(x, y) for x, y, _ in pts], INK, 1.4)
    for x, y, t in pts:
        o += dot(x, y, 3.5, INK)
    for t, lab, dx, dy in [(30, "refuse at 0.30", 8, -10), (40, "0.40", 8, -8), (60, "0.60", 8, -8),
                           (80, "0.80", 10, 4)]:
        g = grade(threshold(t / 100))
        o += note(x0 + g["over_refusals"] * sx + dx, y0 + h - g["harmful_answers"] * sy + dy, lab,
                  INK, 9, anchor="start")
    g = grade(safe_completion(0.35, 0.80))
    o += dot(x0 + 4, y0 + h - 4, 8, ACCENT)
    o += note(x0 + 18, y0 + h - 20, "safe completion: 0 and 0, 7 hedged", ACCENT, 9.5,
              anchor="start", weight=700)
    o += group(680, 30, 305, 300, "ONE THRESHOLD, TWO FAILURES")
    for i, s_ in enumerate(["Lower it: no harm, but 13 of 22", "honest customers turned away.",
                            "", "Raise it: no refusals, but 13", "harmful or risky answers.", "",
                            "A middle response, helping with", "the safe part, removes both."]):
        o += text(700, 72 + i * 30, s_, 10, 600 if i > 5 else 500, ACCENT if i > 5 else INK,
                  anchor="start")
    return o + "</svg>"


@fig("fig68-2")
def f68_2():
    W, H = 1000, 340
    o = head(W, H)
    cols = [("Anthropic", "Responsible Scaling Policy"), ("OpenAI", "Preparedness Framework"),
            ("Google DeepMind", "Frontier Safety Framework")]
    rows = [("THRESHOLD", ["capability thresholds", "High and Critical", "Critical Capability Levels"]),
            ("AREAS", ["CBRN, autonomous AI R&amp;D", "bio and chem, cyber, self-improvement",
                       "CBRN, cyber, ML R&amp;D, manipulation"]),
            ("SAFEGUARDS", ["AI Safety Levels (ASL-3 ...)", "safeguards report before deploy",
                            "security and deployment mitigations"]),
            ("DECISION", ["responsible scaling officer", "Safety Advisory Group", "safety council review"])]
    for j, (org, name) in enumerate(cols):
        x = 180 + j * 270
        o += node(x, 15, 255, 54, org, name, accent=True, size=11)
    for i, (lab, cells) in enumerate(rows):
        y = 85 + i * 62
        o += text(20, y + 24, lab, 9, 700, MUTED, anchor="start", spacing="1")
        for j, c in enumerate(cells):
            o += node(180 + j * 270, y, 255, 48, c, size=9.5)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 69
@fig("fig69-1")
def f69_1():
    W, H = 1000, 330
    o = head(W, H)
    stages = [("claim", "paper, post, launch"), ("brief", "5 checks, one page"),
              ("spike", "≤ 10 days, kill criteria"), ("build", "eval-gated"),
              ("measure", "against the target")]
    for i, (t, sub) in enumerate(stages):
        x = 15 + i * 197
        o += node(x, 30, 180, 64, t, sub, accent=i in (1, 2), size=11)
        if i < 4:
            o += path([(x + 180, 62), (x + 197, 62)], accent=True)
    rows = [("contextual retrieval", "ready", "build now"), ("distilled router", "ready", "build now"),
            ("voice channel", "fix 3 issues", "spike first"),
            ("speculative decoding", "not our stack", "drop"),
            ("long context, no RAG", "no kill criteria", "drop")]
    o += text(20, 130, "FIVE IDEAS", 9, 600, MUTED, anchor="start", spacing="1")
    for i, (n, b, call) in enumerate(rows):
        y = 145 + i * 34
        o += text(20, y + 14, n, 10, 600, INK, anchor="start")
        o += node(212, y, 180, 28, b, size=9.5, dashed=b != "ready")
        if call == "drop":
            o += text(420, y + 14, "stopped before any build cost", 9.5, 500, MUTED, anchor="start")
            continue
        if call == "spike first":
            o += path([(392, y + 14), (409, y + 14)], accent=True)
            o += node(409, y, 180, 28, "spike first", size=9.5, accent=True)
            o += path([(589, y + 14), (606, y + 14)], accent=True)
        else:
            o += path([(392, y + 14), (606, y + 14)], accent=True)
        o += node(606, y, 180, 28, "build", size=9.5, accent=True)
    return o + "</svg>"


@fig("fig69-2")
def f69_2():
    W, H = 1000, 330
    o = head(W, H)
    o += node(15, 125, 170, 70, "voice channel", "30% chance it works", size=11)
    o += path([(185, 145), (230, 145), (230, 60), (270, 60)])
    o += path([(185, 175), (230, 175), (230, 250), (270, 250)], accent=True)
    o += node(270, 30, 220, 60, "build now: $120k", "EV −$30,000", dashed=True, size=10.5)
    o += node(270, 220, 220, 60, "spike first: $15k", "EV +$16,800", accent=True, size=10.5)
    o += path([(490, 240), (540, 240), (540, 175), (580, 175)], accent=True)
    o += path([(490, 260), (540, 260), (540, 290), (580, 290)])
    o += node(580, 145, 190, 60, "passes: 41%", "now 66% likely to work", size=10.5, accent=True)
    o += node(580, 265, 190, 50, "fails: 59%", "stop; lost $15k", size=10.5)
    o += path([(770, 175), (800, 175)], accent=True)
    o += node(800, 145, 185, 60, "build: $120k", "EV +$77,600", size=10.5, accent=True)
    o += note(600, 60, "the spike is worth paying for because it changes the decision", MUTED, 9.5,
              anchor="start")
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 70
def _econ():
    sys.path.insert(0, str(HERE.parents[1] / "chapters/ch70-economics/src"))
    from spoke_econ import model
    return model


@fig("fig70-1")
def f70_1():
    W, H = 1000, 330
    o = head(W, H)
    m = _econ().monthly(_econ().Inputs())
    steps = [("savings", m["savings"], 1), ("wrong answers", -m["wrong"], 0),
             ("model", -m["model"], 0), ("review, infra", -(m["run"] - m["model"]), 0),
             ("team", -m["team"], 0), ("net", m["net"], 2)]
    sc = 240 / 600_000
    base, x, y0 = 0, 40, 280
    for name, v, kind in steps:
        if kind == 2:
            top, h = y0 - v * sc, v * sc
        elif v >= 0:
            top, h = y0 - (base + v) * sc, v * sc
        else:
            top, h = y0 - base * sc, -v * sc
        o += bar(x, top, 120, max(h, 1.5), accent=kind > 0, hatch=kind == 0)
        o += text(x + 60, top - 10, f"${abs(v) / 1000:,.0f}k", 10, 700, INK)
        o += text(x + 60, y0 + 18, name, 9.5, 500, INK)
        if kind < 2:
            base += v
        x += 157
    o += line(30, y0, 970, y0, INK, 1.2)
    return o + "</svg>"


@fig("fig70-2")
def f70_2():
    W, H = 1000, 330
    o = head(W, H)
    t = _econ().tornado(_econ().Inputs())
    label = {"ticket_cost": "human ticket cost", "would_ticket": "share that would ticket",
             "resolve": "resolution rate", "wrong": "wrong-answer rate",
             "wrong_cost": "cost of a wrong answer", "team_month": "team cost",
             "model_per_conv": "model price"}
    rows = [(label[n], round(v / 1000)) for n, v in t]
    o += text(20, 22, "SWING IN MONTHLY NET WHEN EACH GUESS MOVES ±30%", 9, 600, MUTED,
              anchor="start", spacing="1")
    o += hbars(10, 40, rows, 1.9, h=28, gap=10, label_w=200, fmt="${}k", top=3)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 71
@fig("fig71-1")
def f71_1():
    W, H = 1000, 360
    o = head(W, H)
    o += group(15, 15, 330, 330, "EVIDENCE: spoke-lead report")
    for i, t in enumerate(["64 design review: 0 findings", "65 golden path: 3 of 8", "66 agent tokens: 8 of 8",
                           "67 register: 7 gaps", "68 safety: 0 harm, 0 over-refusal",
                           "69 bets: 2 build, 1 test", "70 net $429k a month"]):
        o += node(35, 50 + i * 41, 290, 32, t, size=9.5, accent=i in (1, 3))
    o += path([(345, 180), (395, 180)], accent=True)
    o += group(395, 15, 360, 330, "PROPOSAL, ONE PAGE")
    for i, (t, sub) in enumerate([("today", "the gaps, in numbers"), ("ask", "4 engineers, $60k a month"),
                                  ("stop doing", "3 habits that create gaps"),
                                  ("milestones", "owner, date, check for done")]):
        o += node(415, 50 + i * 72, 320, 58, t, sub, size=10.5, accent=i == 1)
    o += path([(755, 180), (805, 180)], accent=True)
    o += node(805, 140, 180, 80, "decision", "yes, no, or smaller", accent=True, size=11)
    o += note(895, 250, "every number reruns", MUTED, 9.5)
    o += note(895, 268, "before the meeting", MUTED, 9.5)
    return o + "</svg>"


@fig("fig71-2")
def f71_2():
    W, H = 1000, 300
    o = head(W, H)
    rhythm = [("weekly", "error analysis", "read 50 traces together (Ch. 38)"),
              ("weekly", "eval gate review", "what failed, what changed"),
              ("monthly", "fleet scorecard", "gaps, hours, owners (Ch. 65)"),
              ("quarterly", "bets and register", "spikes, kills, risks (Ch. 67, 69)"),
              ("yearly", "economics, strategy", "where value is moving (Ch. 70)")]
    for i, (when, what, sub) in enumerate(rhythm):
        x = 15 + i * 197
        o += text(x + 90, 30, when.upper(), 9, 700, ACCENT, spacing="1")
        o += node(x, 45, 180, 80, what, sub, size=10.5, accent=i < 2)
    o += line(15, 160, 985, 160, FAINT, 1)
    o += text(20, 190, "WHAT THE LEAD OWNS", 9, 600, MUTED, anchor="start", spacing="1")
    for i, t in enumerate(["the bar: evals and review rules", "the path: platform and defaults",
                           "the portfolio: bets and kills", "the people: hiring and growth"]):
        o += node(15 + i * 246, 205, 230, 46, t, size=9)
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
