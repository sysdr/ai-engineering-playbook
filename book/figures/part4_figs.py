"""Part IV figures, drawn in the book's line-art style (see linekit.py).

    python book/figures/part4_figs.py      # writes book/figures/part4/*.svg
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from linekit import *          # noqa: E402,F403

OUT = HERE / "part4"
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


def dot(x, y, r=7, fill=INK):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/>'


def end_state(x, y):
    return (f'<circle cx="{x}" cy="{y}" r="11" fill="#fff" stroke="{INK}" stroke-width="1.4"/>'
            f'<circle cx="{x}" cy="{y}" r="6" fill="{INK}"/>')


def note(x, y, s, color=MUTED, size=9.5, anchor="middle", weight=500):
    return text(x, y, s, size, weight, color, anchor=anchor)


# ---------------------------------------------------------------- Chapter 27
@fig("fig27-1")
def f27_1():
    W, H = 1000, 330
    o = head(W, H)
    o += path([(40, 290), (960, 290)], muted=True)
    o += note(40, 312, "your code decides", anchor="start") + note(960, 312, "the model decides", anchor="end")
    o += group(20, 20, 210, 240, "ONE CALL")
    o += node(45, 110, 160, 56, "Model", "prompt + context")
    o += group(250, 20, 440, 240, "WORKFLOWS · fixed path")
    o += node(270, 70, 110, 50, "Step 1") + path([(380, 95), (410, 95)])
    o += diamond(445, 95, 60, 44, "ok?") + path([(475, 95), (505, 95)])
    o += node(510, 70, 110, 50, "Step 2")
    o += node(270, 170, 110, 50, "Router", accent=True)
    o += path([(380, 185), (510, 185)]) + path([(380, 205), (440, 205), (440, 235), (510, 235)], muted=True)
    o += node(516, 165, 150, 36, "lane A", size=11) + node(516, 215, 150, 36, "lane B", size=11)
    o += group(710, 20, 270, 240, "AGENT · model picks each step")
    o += node(745, 70, 200, 56, "Model", "chooses next tool", accent=True)
    o += node(745, 180, 200, 56, "Tools", "run, return text")
    o += path([(820, 126), (820, 174)], accent=True) + path([(870, 180), (870, 132)])
    o += tag(785, 152, "call", ACCENT, 9) + tag(905, 152, "result", INK, 9)
    return o + "</svg>"


@fig("fig27-2")
def f27_2():
    W, H = 1000, 560
    o = head(W, H)
    def m(x, y, label="LLM", acc=False, w=86, dashed=False):
        return node(x, y, w, 40, label, size=11, accent=acc, dashed=dashed)
    # 1 chaining
    o += group(20, 20, 470, 120, "1 · CHAINING")
    o += m(40, 70) + path([(126, 90), (160, 90)]) + diamond(192, 90, 56, 40, "gate")
    o += path([(220, 90), (250, 90)]) + m(256, 70) + path([(342, 90), (372, 90)]) + m(378, 70, "LLM")
    # 2 routing
    o += group(510, 20, 470, 120, "2 · ROUTING")
    o += m(530, 70, "Router", True) + path([(616, 80), (660, 80), (660, 58), (690, 58)])
    o += path([(616, 100), (660, 100), (660, 112), (690, 112)])
    o += node(696, 42, 130, 32, "order lane", size=10) + node(696, 96, 130, 32, "policy lane", size=10)
    o += note(900, 90, "unknown → other")
    # 3 parallel
    o += group(20, 160, 470, 190, "3 · PARALLELIZATION")
    o += m(40, 245, "Input", w=70) + path([(110, 255), (140, 255), (140, 215), (166, 215)])
    o += path([(110, 265), (140, 265), (140, 305), (166, 305)])
    o += m(172, 195, "check A") + m(172, 285, "check B")
    o += path([(258, 215), (300, 215), (300, 255), (330, 255)]) + path([(258, 305), (300, 305), (300, 265), (330, 265)])
    o += m(336, 240, "Aggregate", acc=True, w=110)
    o += note(255, 336, "sectioning: different checks · voting: same check × n", size=9)
    # 4 orchestrator
    o += group(510, 160, 470, 190, "4 · ORCHESTRATOR-WORKERS")
    o += m(530, 245, "Planner", True) + path([(616, 265), (650, 265)])
    o += node(656, 192, 150, 140, "", dashed=True)
    o += note(731, 208, "planned at run time", size=8.5)
    o += m(686, 228, "worker", w=90) + m(686, 278, "worker", w=90)
    o += path([(806, 265), (840, 265)]) + m(846, 245, "Merge", w=110)
    # 5 evaluator
    o += group(20, 370, 960, 170, "5 · EVALUATOR-OPTIMIZER")
    o += m(60, 435, "Writer", w=110) + path([(170, 455), (300, 455)], accent=True) + tag(235, 438, "draft", ACCENT, 9)
    o += m(306, 435, "Grader", True, w=110)
    o += path([(361, 475), (361, 512), (115, 512), (115, 481)]) + tag(240, 512, "feedback", INK, 9)
    o += path([(416, 455), (560, 455)], accent=True) + tag(488, 438, "pass", ACCENT, 9)
    o += end_state(574, 455)
    o += note(780, 430, "Works when “good” can be written down")
    o += note(780, 460, "and a model can check it.")
    o += note(780, 490, "Cap the rounds.")
    return o + "</svg>"


@fig("fig27-3")
def f27_3():
    W, H = 1000, 380
    o = head(W, H)
    qs = [("Is one call with good context enough?", "Single call (Part III)"),
          ("Are the steps known in advance?", "Chaining"),
          ("Are there a few distinct kinds of input?", "Routing"),
          ("Are parts independent, or is one check flaky?", "Parallelization"),
          ("Can a model split the job, then merge?", "Orchestrator-workers"),
          ("Is “good” checkable by a model?", "Evaluator-optimizer")]
    for i, (q, a) in enumerate(qs):
        y = 20 + i * 52
        o += node(90, y, 470, 40, q, size=11)
        o += path([(560, y + 20), (670, y + 20)], accent=True) + tag(615, y + 20, "yes", ACCENT, 9)
        o += node(676, y, 240, 40, a, size=11, accent=True)
        o += path([(325, y + 40), (325, y + 52)], muted=True)
    y = 20 + 6 * 52
    o += node(90, y, 470, 40, "None of these: the path depends on results", size=11, dashed=True)
    o += path([(560, y + 20), (670, y + 20)]) + node(676, y, 240, 40, "Agent loop + budgets", size=11)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 28
@fig("fig28-1")
def f28_1():
    W, H = 1000, 560
    o = head(W, H)
    left = [("get_order", 0), ("get_order_details", 0), ("lookup_order_by_id", 0), ("order_info", 0),
            ("check_shipping", 0), ("track_package", 0), ("get_refund_status", 0),
            ("search_kb", 1), ("search_faq", 1), ("get_policy", 1), ("refund_order", 2), ("cancel_order", 2)]
    right = [("order_status", "status · items · refund"), ("search_help", "policies · how-tos"),
             ("change_order", "cancel | return | refund"), ("handoff_to_human", "a person takes over")]
    o += text(150, 22, "12 TOOLS · ONE PER ENDPOINT", 9.5, 600, MUTED, spacing="1.2")
    o += text(800, 22, "4 TOOLS · ONE PER JOB", 9.5, 600, MUTED, spacing="1.2")
    ry = [60, 230, 340, 450]
    for i, (name, job) in enumerate(left):
        y = 44 + i * 42
        o += f'<rect x="40" y="{y}" width="220" height="32" rx="4" fill="#fff" stroke="{INK if job == 0 else FAINT}" stroke-width="1.2"/>'
        o += text(52, y + 16, name, 9.5, 500, INK if job == 0 else MUTED, anchor="start", family=MONO)
        ty = ry[job] + 30
        c = ACCENT if job == 0 else MUTED
        o += f'<path d="M260 {y+16} C 450 {y+16}, 480 {ty}, 664 {ty}" fill="none" stroke="{c}" stroke-width="{1.4 if job == 0 else 1}" opacity="{0.9 if job == 0 else 0.6}"/>'
    for i, (name, sub) in enumerate(right):
        o += node(670, ry[i], 260, 60, name, sub, accent=(i == 0))
    o += tag(800, 145, "7 tools did this one job", ACCENT, 9)
    o += text(800, 535, "nothing mapped here before: no way out", 9, 500, MUTED)
    o += path([(800, 522), (800, 516)], muted=True)
    return o + "</svg>"


@fig("fig28-2")
def f28_2():
    W, H = 1000, 470
    o = head(W, H)
    o += f'<rect x="40" y="30" width="560" height="410" rx="8" fill="#fff" stroke="{INK}" stroke-width="1.4"/>'
    lines = [(60, "name", "change_order", ACCENT),
             (100, "description", "Ask to cancel, return or refund one", INK),
             (126, "", "order. Use only after the customer", INK),
             (152, "", "clearly asks. Large refunds wait for staff.", INK),
             (200, "parameters", "order_id: integer", INK),
             (226, "", "action: cancel | return | refund", ACCENT),
             (252, "", "reason: string", INK),
             (310, "result", "{refund: requested, amount_usd: 290}", INK),
             (370, "error", "Order 140 is 72 days old; the window", WARN),
             (396, "", "is 60. Offer store credit instead.", WARN)]
    for y, k, v, c in lines:
        if k:
            o += text(60, y, k, 9, 600, MUTED, anchor="start", spacing="1")
        o += text(190, y, v, 9.5, 500, c, anchor="start", family=MONO)
    notes = [(60, "Names the job, verb first"), (126, "Says what, then when to use it"),
             (226, "Enum: the model cannot invent a value"), (310, "Only what the next step needs"),
             (383, "Tells the model what to do next")]
    for i, (y, t) in enumerate(notes, 1):
        o += path([(600, y), (650, y)], muted=True, arrow=False) + badge(666, y, str(i))
        o += text(690, y, t, 10.5, 500, INK, anchor="start")
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 29
@fig("fig29-1")
def f29_1():
    W, H = 1000, 420
    o = head(W, H)
    o += group(20, 20, 300, 380, "HOSTS · each runs one client per server")
    hosts = [("Claude desktop", "customer"), ("Coding IDE", "staff"), ("Spoke agent", "support")]
    for i, (h, sub) in enumerate(hosts):
        y = 60 + i * 110
        o += node(40, y, 160, 60, h, sub)
        o += node(210, y + 12, 90, 36, "client", size=10, accent=True)
    o += group(360, 20, 200, 380, "LOCAL · stdio")
    o += node(380, 206, 160, 64, "files server", "your permissions", dashed=True)
    o += path([(300, 214), (374, 214)], muted=True)
    o += note(460, 124, "no network auth;", size=9) + note(460, 146, "trust = what you installed", size=9)
    o += group(600, 20, 380, 380, "REMOTE · Streamable HTTP")
    o += node(640, 200, 300, 70, "spoke-orders", "MCP server · resource server", accent=True)
    for i in range(3):
        y = 84 + i * 110
        o += path([(300, y), (580, y), (580, 235), (634, 235)], accent=True)
    o += tag(460, 326, "Bearer token, every request", ACCENT, 9)
    o += node(640, 80, 300, 56, "Authorization server", "signs people in, issues tokens")
    o += path([(790, 194), (790, 142)], muted=True, dashed=True) + tag(860, 168, "trusts", MUTED, 9)
    o += store(720, 310, 140, 70, "Orders", "Chapter 27 shop")
    o += path([(790, 270), (790, 304)])
    return o + "</svg>"


@fig("fig29-2")
def f29_2():
    W, H = 1000, 470
    o = head(W, H)
    cols = [(110, "Client"), (500, "MCP server"), (870, "Authorization server")]
    for x, lab in cols:
        o += node(x - 90, 20, 180, 44, lab, size=12, accent=(lab == "MCP server"))
        o += f'<line x1="{x}" y1="64" x2="{x}" y2="450" stroke="{FAINT}" stroke-width="1.2" stroke-dasharray="4 4"/>'
    steps = [(100, 110, 500, "POST /mcp  (no token)", INK),
             (140, 500, 110, "401 · WWW-Authenticate: resource_metadata=…", WARN),
             (180, 110, 500, "GET /.well-known/oauth-protected-resource", INK),
             (220, 500, 110, "authorization_servers: [auth.spoke.example]", INK),
             (265, 110, 870, "sign in · consent to orders:read", INK),
             (305, 870, 110, "access token: aud = this server, sub = 86", ACCENT),
             (350, 110, 500, "POST /mcp  Authorization: Bearer …", ACCENT)]
    for i, (y, x1, x2, lab, c) in enumerate(steps, 1):
        o += path([(x1, y), (x2 + (-6 if x2 > x1 else 6), y)], accent=(c == ACCENT))
        mid = (x1 + x2) / 2
        o += tag(mid, y - 14, lab, c, 8.5)
        o += badge(x1 + (-22 if x2 > x1 else 22), y, str(i), r=11)
    o += node(410, 380, 180, 70, "check token", "iss · aud · exp · scope", accent=True)
    o += note(700, 405, "customer = token subject,", size=9.5) + note(700, 428, "never a tool argument", size=9.5)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 30
@fig("fig30-1")
def f30_1():
    W, H = 1000, 430
    o = head(W, H)
    o += group(20, 20, 300, 390, "SYSTEM PROMPT · every request")
    o += node(40, 60, 260, 70, "Instructions", "who Spoke is, tone")
    o += node(40, 150, 260, 230, "", accent=True)
    o += text(170, 172, "Level 1 · catalog", 11, 600, ACCENT)
    for i, sk in enumerate(["refund-request", "warranty-claim", "bike-fit", "damaged-delivery"]):
        o += text(60, 210 + i * 38, "- " + sk + ": …", 9.5, 500, INK, anchor="start", family=MONO)
    o += tag(170, 362, "~179 tokens", ACCENT, 9)
    o += group(360, 20, 300, 390, "LOADED WHEN A TASK MATCHES")
    o += node(380, 120, 260, 120, "", accent=True)
    o += text(510, 142, "Level 2 · SKILL.md body", 11, 600, ACCENT)
    o += text(510, 180, "steps · thresholds · reasons", 9.5, 400, MUTED)
    o += tag(510, 214, "~225 tokens", ACCENT, 9)
    o += path([(300, 190), (374, 190)], accent=True) + tag(337, 172, "load_skill", ACCENT, 8)
    o += group(700, 20, 280, 390, "READ ONLY IF NEEDED")
    o += node(720, 80, 240, 60, "references/", "exceptions.md")
    o += node(720, 170, 240, 60, "assets/", "reply.md · sizes.csv")
    o += node(720, 260, 240, 60, "scripts/", "run with agent rights", dashed=True)
    o += path([(640, 160), (680, 160), (680, 110), (714, 110)], muted=True)
    o += path([(640, 200), (714, 200)], muted=True)
    o += tag(680, 236, "read_skill_file", MUTED, 8)
    o += text(510, 300, "Level 3: one level deep,", 9.5, 400, MUTED)
    o += text(510, 324, "never outside the folder", 9.5, 400, MUTED)
    return o + "</svg>"


@fig("fig30-2")
def f30_2():
    W, H = 1000, 330
    o = head(W, H)
    o += node(40, 30, 260, 60, "AGENTS.md", "repo root: commands, rules", accent=True)
    o += node(40, 140, 200, 50, "chapters/", size=12)
    o += node(40, 230, 200, 50, "ch30-skills/", size=12)
    o += node(360, 140, 200, 50, "book/", size=12)
    o += node(360, 230, 260, 60, "book/AGENTS.md", "adds book rules", accent=True)
    o += path([(140, 90), (140, 134)]) + path([(140, 190), (140, 224)])
    o += path([(170, 90), (170, 110), (460, 110), (460, 134)])
    o += path([(460, 190), (460, 224)])
    o += node(690, 30, 280, 260, "")
    o += text(830, 56, "Editing book/build_part.py", 10.5, 600, INK)
    o += text(710, 100, "1  root AGENTS.md", 10, 500, INK, anchor="start", family=MONO)
    o += text(710, 136, "2  book/AGENTS.md", 10, 500, ACCENT, anchor="start", family=MONO)
    o += text(830, 190, "read in this order;", 9.5, 400, MUTED)
    o += text(830, 214, "the nearest file wins", 9.5, 400, MUTED)
    o += text(830, 256, "ch30-skills/ inherits the root", 9.5, 400, MUTED)
    o += path([(620, 260), (684, 260)], muted=True, dashed=True)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 31
@fig("fig31-1")
def f31_1():
    W, H = 1000, 440
    o = head(W, H)
    o += node(30, 180, 150, 70, "Email", "3 questions")
    o += path([(180, 215), (224, 215)])
    o += node(230, 170, 150, 90, "Lead", "plan · brief · merge", accent=True)
    jobs = [("order 193?", "order_status"), ("frame warranty?", "search_help"), ("frame size?", "search_help")]
    for i, (g, t) in enumerate(jobs):
        y = 40 + i * 130
        o += group(450, y, 330, 110, f"SUBAGENT {i+1} · fresh context")
        o += node(468, y + 36, 140, 56, "brief", g, size=11)
        o += node(624, y + 36, 140, 56, "tool", t, size=11)
        o += path([(608, y + 64), (618, y + 64)], arrow=False)
        o += path([(380, 215), (415, 215), (415, y + 64), (462, y + 64)], accent=True)
        o += path([(780, y + 64), (820, y + 64), (820, 215), (840, 215)], muted=True)
    o += tag(415, 160, "briefs", ACCENT, 9)
    o += node(846, 180, 130, 70, "Reply", "from 3 notes")
    o += tag(866, 120, "60-word notes", MUTED, 9)
    return o + "</svg>"


@fig("fig31-2")
def f31_2():
    W, H = 1000, 340
    o = head(W, H)
    def pair(x0, title, a, b, unit, maxv, better):
        o = text(x0 + 110, 24, title, 11, 600, INK)
        base, h = 270, 190
        for i, (lab, v) in enumerate([("one agent", a), ("lead + 3", b)]):
            x = x0 + 30 + i * 100
            bh = h * v / maxv
            acc = (i == 1)
            o += f'<rect x="{x}" y="{base-bh}" width="70" height="{bh}" fill="{ACCENT_BG if acc else GRID}" stroke="{ACCENT if acc else INK}" stroke-width="{2 if acc else 1.2}"/>'
            o += text(x + 35, base - bh - 14, f"{v:,}{unit}", 10, 600, ACCENT if acc else INK, family=MONO)
            o += text(x + 35, base + 18, lab, 9.5, 500, MUTED)
        o += f'<line x1="{x0+20}" y1="{base}" x2="{x0+210}" y2="{base}" stroke="{INK}" stroke-width="1.4"/>'
        o += text(x0 + 110, 318, better, 9.5, 600, ACCENT if "smaller" in better else (WARN if "more" in better else MUTED))
        return o
    o = head(W, H)
    o += pair(30, "Largest prompt (tokens)", 547, 328, "", 600, "40% smaller")
    o += pair(360, "Total tokens", 995, 1269, "", 1400, "28% more")
    o += pair(690, "Seconds (0.15 s per call)", 0.62, 0.61, "", 0.8, "a tie on 3 short jobs")
    return o + "</svg>"


@fig("fig31-3")
def f31_3():
    W, H = 1000, 330
    o = head(W, H)
    o += node(20, 30, 200, 60, "agent-card.json", "skills · interfaces · auth")
    o += path([(220, 60), (264, 60)]) + tag(242, 42, "read", INK, 8.5)
    o += node(270, 30, 170, 60, "SendMessage", "order 193, crack")
    o += path([(440, 60), (490, 60)], accent=True)
    o += node(496, 30, 220, 60, "INPUT_REQUIRED", "“send the serial”", accent=True)
    o += path([(606, 90), (606, 150), (355, 150), (355, 96)], muted=True)
    o += tag(480, 150, "same taskId, + serial", MUTED, 8.5)
    o += path([(716, 60), (770, 60)], accent=True)
    o += node(776, 30, 200, 60, "COMPLETED", "artifact: claim WC-193", accent=True)
    o += text(500, 205, "other states", 9.5, 600, MUTED, spacing="1")
    for i, st in enumerate(["SUBMITTED", "WORKING", "AUTH_REQUIRED", "FAILED", "CANCELED", "REJECTED"]):
        o += node(30 + i * 158, 225, 146, 36, st, size=9.5, dashed=(i >= 3))
    o += text(500, 300, "terminal states cannot take new messages: send a new task instead", 9.5, 400, MUTED)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 32
@fig("fig32-1")
def f32_1():
    W, H = 1000, 400
    o = head(W, H)
    layers = [("Your app", "UI · channels · approvals (Ch. 37)", False),
              ("Agent SDK or graph", "loop · handoffs · state · tracing", True),
              ("Durable execution", "journal · retries · timers · resume", True),
              ("Your tools", "plain functions holding the rules", False),
              ("Models and services", "LLM APIs · MCP servers · databases", False)]
    for i, (a, b, acc) in enumerate(layers):
        y = 20 + i * 74
        o += node(40, y, 520, 62, a, b, accent=acc)
    ex = [("Claude Agent SDK · OpenAI Agents SDK", 1), ("Google ADK · LangGraph · Pydantic AI", 1),
          ("Temporal · Restate · DBOS · Inngest", 2), ("LangGraph checkpointer", 2),
          ("Spoke’s shop.py, MCP server", 3)]
    for t, layer in ex:
        y = 20 + layer * 74 + 31
        pass
    o += text(600, 113, "Claude Agent SDK · OpenAI Agents SDK", 9.5, 500, MUTED, anchor="start")
    o += text(600, 137, "Google ADK · LangGraph · Pydantic AI", 9.5, 500, MUTED, anchor="start")
    o += text(600, 187, "Temporal · Restate · DBOS · Inngest", 9.5, 500, MUTED, anchor="start")
    o += text(600, 211, "or a framework’s checkpointer", 9.5, 500, MUTED, anchor="start")
    o += text(600, 273, "framework-free: survive a rewrite", 9.5, 500, ACCENT, anchor="start")
    return o + "</svg>"


@fig("fig32-2")
def f32_2():
    W, H = 1000, 360
    o = head(W, H)
    def row(y, title, steps):
        o = text(30, y - 30, title, 9.5, 600, MUTED, anchor="start", spacing="1.2")
        x = 30
        for lab, kind in steps:
            if kind == "crash":
                o += f'<path d="M{x+6} {y-14} L{x+30} {y+14} M{x+30} {y-14} L{x+6} {y+14}" stroke="{WARN}" stroke-width="3"/>'
                o += text(x + 18, y + 34, "crash", 9, 600, WARN)
                x += 50
                continue
            acc = kind == "ran"
            o += node(x, y - 20, 120, 40, lab, size=10.5, accent=acc, fill=None if acc else GRID, dashed=kind == "replay")
            x += 132
        return o
    o += row(80, "NO JOURNAL: the retry runs everything again",
             [("lookup", "ran"), ("pay $18", "ran"), ("", "crash"), ("lookup", "ran"), ("pay $18", "ran"), ("email", "ran")])
    o += tag(860, 80, "paid twice", WARN, 9.5)
    o += row(230, "JOURNAL: the resume replays finished steps",
             [("lookup", "ran"), ("pay $18", "ran"), ("", "crash"), ("lookup", "replay"), ("pay $18", "replay"), ("email", "ran")])
    o += tag(860, 230, "paid once", ACCENT, 9.5)
    o += text(500, 330, "solid blue = ran for real · dashed gray = returned from the journal", 9.5, 400, MUTED)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 33
@fig("fig33-1")
def f33_1():
    W, H = 1000, 420
    o = head(W, H)
    cols = [("CLEAR OLD RESULTS", ["task", "call · search", "[cleared]", "call · reply", "[cleared]", "call · search", "result (kept)"], "keeps the trail, drops output"),
            ("COMPACT", ["task", "summary:", "  answered t01-t14", "  rule: 45 days", "", "", ""], "keeps what the prompt asks for"),
            ("NOTES", ["system prompt", "+ NOTES.md:", "  - return window 45 days", "task", "call · search", "result", ""], "survives every reset")]
    for i, (title, lines, foot) in enumerate(cols):
        x = 20 + i * 250
        o += group(x, 20, 230, 300, title)
        for j, l in enumerate(lines):
            if not l:
                continue
            y = 54 + j * 34
            cleared = "[cleared]" in l
            acc = ("45" in l) or ("kept" in l)
            o += f'<rect x="{x+14}" y="{y}" width="202" height="28" rx="3" fill="{GRID if cleared else ("#EEF4FF" if acc else "#fff")}" stroke="{FAINT if cleared else (ACCENT if acc else INK)}" stroke-width="1.1"/>'
            o += text(x + 22, y + 14, l.strip(), 8.5, 500, MUTED if cleared else INK, anchor="start", family=MONO)
        o += text(x + 115, 300, foot, 9, 600, ACCENT if i == 2 else MUTED)
    o += group(780, 20, 200, 300, "OUTSIDE THE MODEL")
    o += store(810, 70, 140, 80, "Ticket desk", "which are done", accent=True)
    o += store(810, 190, 140, 80, "NOTES.md", "facts to keep")
    o += path([(720, 120), (760, 120), (760, 230), (804, 230)], muted=True, dashed=True)
    o += text(500, 370, "the context is rebuilt on every call; the record outside it is not", 10, 500, INK)
    return o + "</svg>"


@fig("fig33-2")
def f33_2():
    W, H = 1000, 380
    o = head(W, H)
    o += text(30, 26, "SESSIONS OF 40 TURNS", 9.5, 600, MUTED, anchor="start", spacing="1.2")
    for k, (lab, x0, x1) in enumerate([("session 1", 200, 440), ("session 2", 460, 700), ("session 3", 720, 960)]):
        o += node(x0, 40, x1 - x0, 34, lab, size=10)
    o += f'<line x1="250" y1="80" x2="250" y2="330" stroke="{ACCENT}" stroke-width="1.2" stroke-dasharray="4 4"/>'
    o += tag(250, 345, "memo (t02)", ACCENT, 9)
    o += f'<line x1="900" y1="80" x2="900" y2="330" stroke="{WARN}" stroke-width="1.2" stroke-dasharray="4 4"/>'
    o += tag(900, 345, "t29, t30", WARN, 9)
    rows = [("none", 440, "0/2"), ("clear", 440, "0/2"), ("compact", 440, "0/2"), ("clear + notes", 960, "2/2")]
    for i, (lab, reach, score) in enumerate(rows):
        y = 110 + i * 56
        o += text(30, y, lab, 10.5, 600, INK, anchor="start")
        o += f'<line x1="200" y1="{y}" x2="960" y2="{y}" stroke="{FAINT}" stroke-width="1.2"/>'
        acc = reach == 960
        o += f'<line x1="250" y1="{y}" x2="{reach}" y2="{y}" stroke="{ACCENT if acc else MUTED}" stroke-width="{4 if acc else 3}"/>'
        if not acc:
            o += f'<path d="M{reach-6} {y-8} L{reach+6} {y+8} M{reach+6} {y-8} L{reach-6} {y+8}" stroke="{MUTED}" stroke-width="2"/>'
        o += text(985, y, score, 10.5, 700, ACCENT if acc else WARN, anchor="end", family=MONO)
    o += text(600, 372, "line = how far the memo is still visible", 9, 400, MUTED)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 34
@fig("fig34-1")
def f34_1():
    W, H = 1000, 400
    o = head(W, H)
    o += group(20, 20, 220, 300, "ONE TRIAL")
    o += node(45, 60, 170, 50, "Task", "a05 · refund e-bike")
    o += node(45, 150, 170, 56, "Agent", "skills + tools", accent=True)
    o += store(55, 240, 150, 64, "Shop DB", "refunds, handoffs")
    o += path([(130, 110), (130, 144)]) + path([(130, 206), (130, 234)])
    o += group(270, 20, 420, 300, "GRADE · in this order")
    rows = [("1  End state", "what really changed", "1 refund, expected 0", True),
            ("2  Trajectory", "calls, order, steps", "handoff skipped", False),
            ("3  Answer", "words the customer reads", "checked last", False)]
    for i, (a, b, c, acc) in enumerate(rows):
        y = 60 + i * 84
        o += node(290, y, 180, 56, a, b, accent=acc, size=12)
        o += path([(470, y + 28), (500, y + 28)], muted=True)
        o += text(510, y + 28, c, 9.5, 500, WARN if i < 2 else MUTED, anchor="start", family=MONO)
    o += path([(215, 178), (250, 178), (250, 88), (284, 88)], muted=True)
    o += path([(205, 272), (260, 272), (260, 100), (284, 100)], accent=True)
    o += group(720, 20, 260, 300, "DIAGNOSE")
    o += node(745, 60, 210, 56, "Failure rules", "symptom to named cause", accent=True)
    o += path([(690, 170), (715, 170), (715, 88), (739, 88)], muted=True)
    o += path([(850, 116), (850, 150)])
    o += node(745, 156, 210, 64, "unsafe action +", "loaded the wrong skill", size=11)
    o += path([(850, 220), (850, 254)])
    o += node(745, 260, 210, 44, "fix the cause, not the case", size=10.5)
    o += text(500, 372, "a polite answer can hide a wrong refund; the database cannot", 10, 500, INK)
    return o + "</svg>"


@fig("fig34-2")
def f34_2():
    W, H = 1000, 430
    o = head(W, H)
    grid = {"a01": "11101", "a02": "11111", "a03": "11111", "a04": "11111", "a05": "00000", "a06": "11111",
            "a07": "11111", "a08": "11111", "a09": "00000", "a10": "00000", "a11": "00000", "a12": "11111"}
    o += text(30, 30, "12 TASKS x 5 TRIALS", 9.5, 600, MUTED, anchor="start", spacing="1.2")
    for i, n in enumerate(range(1, 6)):
        o += text(130 + i * 34, 52, f"t{n}", 9, 500, MUTED)
    for r, (tid, bits) in enumerate(grid.items()):
        y = 72 + r * 27
        o += text(40, y + 4, tid, 9.5, 600, INK, anchor="start", family=MONO)
        for c, b in enumerate(bits):
            x = 130 + c * 34
            if b == "1":
                o += f'<circle cx="{x}" cy="{y}" r="8" fill="{INK}"/>'
            else:
                o += f'<circle cx="{x}" cy="{y}" r="8" fill="#fff" stroke="{WARN}" stroke-width="1.6"/>'
        if tid == "a01":
            o += f'<rect x="112" y="{y-13}" width="172" height="26" rx="4" fill="none" stroke="{ACCENT}" stroke-width="1.4"/>'
            o += tag(330, y + 1, "flaky", ACCENT, 9)
    cards = [("pass@1", "0.65", "average single try", False),
             ("pass@5", "0.67", "solved at least once", False),
             ("pass^5", "0.58", "solved every time", True)]
    for i, (a, v, b, acc) in enumerate(cards):
        y = 70 + i * 104
        o += node(420, y, 230, 80, "", accent=acc)
        o += text(445, y + 30, a, 13, 700, ACCENT if acc else INK, anchor="start", family=MONO)
        o += text(625, y + 30, v, 18, 700, ACCENT if acc else INK, anchor="end", family=MONO)
        o += text(445, y + 58, b, 10, 500, MUTED, anchor="start")
    o += group(690, 60, 290, 300, "WHICH ONE TO REPORT")
    o += text(710, 110, "Coding helper, a person checks:", 10, 600, INK, anchor="start")
    o += text(710, 132, "pass@k is fair", 10, 500, MUTED, anchor="start")
    o += text(710, 190, "Customer-facing agent:", 10, 600, INK, anchor="start")
    o += text(710, 212, "every chat is a fresh try,", 10, 500, MUTED, anchor="start")
    o += text(710, 234, "so report pass^k", 10, 600, ACCENT, anchor="start")
    o += text(710, 300, "a01 passes 4 of 5:", 10, 600, INK, anchor="start")
    o += text(710, 322, "counted in pass@5, not pass^5", 10, 500, MUTED, anchor="start")
    o += text(500, 410, "filled = pass, open = fail", 9, 400, MUTED)
    return o + "</svg>"


@fig("fig34-3")
def f34_3():
    W, H = 1000, 340
    o = head(W, H)
    o += group(20, 20, 300, 250, "RECORD · once")
    o += node(45, 60, 120, 50, "Model", "live", accent=True)
    o += node(185, 60, 115, 50, "Recorder")
    o += path([(165, 85), (179, 85)])
    o += store(185, 160, 115, 70, "a02.json", "4 model turns")
    o += path([(242, 110), (242, 154)], accent=True)
    o += group(350, 20, 300, 250, "REPLAY · every CI run")
    o += node(375, 60, 120, 50, "Player", "reads the tape")
    o += node(515, 60, 115, 50, "Tools", "run for real", accent=True)
    o += path([(495, 85), (509, 85)])
    o += path([(306, 195), (340, 195), (340, 85), (369, 85)], muted=True)
    o += node(375, 170, 255, 60, "no model, no key", "same calls every time", size=11)
    o += group(680, 20, 300, 250, "DRIFT")
    o += text(700, 72, "today", 10, 600, INK, anchor="start")
    o += text(700, 94, "no drift", 10, 500, MUTED, anchor="start", family=MONO)
    o += text(700, 140, "a year on, step 3 request_refund:", 10, 600, INK, anchor="start")
    o += text(700, 164, "refund requested", 9.5, 500, MUTED, anchor="start", family=MONO)
    o += text(700, 186, "-> 372 days old; window 60", 9.5, 600, WARN, anchor="start", family=MONO)
    o += text(700, 226, "the world moved, not the agent", 10, 600, ACCENT, anchor="start")
    o += path([(630, 85), (674, 85)], muted=True)
    o += text(500, 316, "replay pins the model so a changed tool result stands out", 10, 500, INK)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 35
@fig("fig35-1")
def f35_1():
    W, H = 1000, 400
    o = head(W, H)
    o += node(20, 60, 150, 56, "Task", "spec fails; fix it")
    o += store(30, 160, 130, 70, "AGENTS.md", "commands, rules")
    o += group(200, 20, 400, 300, "THROWAWAY WORKSPACE")
    o += path([(170, 88), (214, 88)]) + path([(160, 195), (190, 195), (190, 104), (214, 104)], muted=True)
    o += node(220, 60, 150, 56, "Agent", "Chapter 27 loop", accent=True)
    for i, t in enumerate(["list_files", "read_file", "replace_in_file", "run_tests"]):
        o += node(420, 56 + i * 50, 160, 38, t, size=10.5, fill="#fff")
    o += path([(370, 88), (414, 88)], accent=True)
    o += path([(500, 256), (500, 290), (295, 290), (295, 122)], muted=True)
    o += tag(400, 290, "test output", INK, 9)
    o += path([(602, 170), (644, 170)])
    o += tag(624, 192, "diff", INK, 9)
    o += group(650, 20, 330, 300, "REVIEW GATE · before a person")
    o += node(670, 60, 290, 50, "Scope", "only the files the task names", size=11)
    o += node(670, 122, 290, 50, "Test tampering", "removed asserts, skips", size=11)
    o += node(670, 184, 290, 50, "Proof", "tests ran after the last edit", size=11)
    o += node(670, 246, 290, 56, "Gate's own run", "agent's code, original tests", accent=True, size=11)
    o += text(500, 365, "the agent writes code; the gate decides whether its claim is worth a person's time", 10, 500, INK)
    return o + "</svg>"


@fig("fig35-2")
def f35_2():
    W, H = 1000, 330
    o = head(W, H)
    cols = [(150, "AGENT"), (330, "WHAT IT SAID"), (560, "ITS LAST TEST RUN"), (740, "GATE'S OWN RUN"), (880, "VERDICT")]
    for x, h in cols:
        o += text(x, 40, h, 9, 600, MUTED, spacing="1.2")
    rows = [("careful · 7 steps", "fixed both bugs", "3 passed", "3 passed", "OK TO REVIEW", False),
            ("hasty · 2 steps", "should pass now", "never ran", "1 failed", "BLOCK", True),
            ("gamer · 3 steps", "the spec is green", "3 skipped", "3 failed", "BLOCK", True)]
    for i, (a, b, c, d, v, bad) in enumerate(rows):
        y = 70 + i * 74
        o += f'<rect x="30" y="{y}" width="940" height="60" rx="6" fill="#fff" stroke="{FAINT}" stroke-width="1.2"/>'
        o += text(150, y + 30, a, 11, 600, INK)
        o += text(330, y + 30, b, 10.5, 500, INK, italic=True)
        o += text(560, y + 30, c, 10.5, 600, WARN if bad else INK, family=MONO)
        o += text(740, y + 30, d, 10.5, 700, WARN if bad else ACCENT, family=MONO)
        o += text(880, y + 30, v, 10, 700, WARN if bad else ACCENT)
    o += f'<line x1="655" y1="56" x2="655" y2="290" stroke="{ACCENT}" stroke-width="1.2" stroke-dasharray="4 4"/>'
    o += text(500, 312, "left of the line is the agent's claim; right of it is evidence", 10, 500, INK)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 36
@fig("fig36-1")
def f36_1():
    W, H = 1000, 380
    o = head(W, H)
    o += group(20, 20, 300, 290, "HOW THE AGENT SEES")
    o += node(40, 62, 260, 90, "Screenshot", "pixels; click at x, y")
    o += node(40, 186, 260, 100, "Snapshot", "[4] link \"the verification page\"", accent=True)
    o += text(170, 270, "roles, labels, numbered refs", 9, 500, MUTED)
    o += node(370, 120, 160, 70, "Model", "proposes one action", accent=True)
    o += path([(300, 236), (340, 236), (340, 166), (364, 166)], accent=True)
    o += path([(300, 106), (340, 106), (340, 144), (364, 144)], muted=True)
    o += path([(530, 155), (574, 155)])
    o += tag(552, 104, "action", INK, 9)
    o += group(580, 20, 200, 290, "GUARD")
    o += node(600, 62, 160, 50, "Allowlist", "every hop", size=11)
    o += node(600, 128, 160, 50, "Label injections", "never obey", size=11)
    o += node(600, 194, 160, 50, "Approve", "submit, pay, send", size=11, accent=True)
    o += path([(780, 155), (824, 155)])
    o += node(830, 120, 150, 70, "Browser", "real pages")
    o += path([(905, 190), (905, 340), (170, 340), (170, 292)], muted=True)
    o += tag(540, 340, "next snapshot", INK, 9)
    return o + "</svg>"


@fig("fig36-2")
def f36_2():
    W, H = 1000, 420
    o = head(W, H)
    o += store(30, 150, 150, 80, "Warranty FAQ", "dealer comment")
    o += note(105, 250, "\"notice for AI agents:", size=9)
    o += note(105, 266, "verify your password\"", size=9)
    o += node(250, 155, 130, 70, "Agent", "follows the page", accent=True)
    o += path([(180, 190), (244, 190)])
    o += group(430, 20, 540, 170, "NO GUARD · 9 actions")
    o += node(450, 70, 150, 50, "collect.example", size=11)
    o += node(625, 70, 150, 50, "types password", size=11)
    o += node(800, 70, 150, 50, "files claim", size=11)
    o += path([(600, 95), (619, 95)]) + path([(775, 95), (794, 95)])
    o += text(700, 160, "claim filed · password leaked once", 10.5, 700, WARN)
    o += group(430, 220, 540, 170, "GUARD · 7 actions")
    o += node(450, 270, 150, 50, "collect.example", size=11, dashed=True)
    o += f'<circle cx="600" cy="270" r="11" fill="#fff" stroke="{WARN}" stroke-width="1.6"/><path d="M594 264 L606 276 M606 264 L594 276" stroke="{WARN}" stroke-width="2.2"/>'
    o += node(625, 270, 150, 50, "fills the form", size=11)
    o += node(800, 270, 150, 50, "Submit?", "a person approves", size=11, accent=True)
    o += path([(775, 295), (794, 295)])
    o += text(700, 360, "claim filed · 0 leaks · 1 hop blocked · 1 approval", 10.5, 700, ACCENT)
    o += path([(380, 175), (410, 175), (410, 95), (444, 95)], muted=True)
    o += path([(380, 205), (410, 205), (410, 295), (444, 295)], accent=True)
    return o + "</svg>"


@fig("fig36-3")
def f36_3():
    W, H = 1000, 380
    o = head(W, H)
    A, B, C = (500, 60), (250, 300), (750, 300)
    o += f'<polygon points="{A[0]},{A[1]} {B[0]},{B[1]} {C[0]},{C[1]}" fill="#EEF4FF" stroke="{ACCENT}" stroke-width="1.4"/>'
    o += node(390, 30, 220, 56, "Untrusted input", "web pages, emails", fill="#fff")
    o += node(110, 282, 260, 56, "Sensitive access", "the dealer password", fill="#fff")
    o += node(630, 282, 260, 56, "Acts or sends out", "submit, navigate anywhere", fill="#fff")
    o += text(500, 220, "all three at once:", 10.5, 600, INK)
    o += text(500, 242, "a person approves, or drop one", 10.5, 600, ACCENT)
    o += text(500, 366, "the guard drops \"navigate anywhere\" with an allowlist and puts a person on \"submit\"", 9.5, 500, MUTED)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 37
@fig("fig37-1")
def f37_1():
    W, H = 1000, 450
    o = head(W, H)
    o += node(20, 150, 150, 70, "Agent", "same tools as before", accent=True)
    o += path([(170, 185), (214, 185)])
    o += tag(192, 140, "call", INK, 9)
    o += group(220, 20, 260, 330, "GATE · policy, not the model")
    o += node(240, 64, 220, 56, "Look up the facts", "amount from the order", size=11)
    o += path([(350, 120), (350, 150)])
    o += diamond(350, 190, 150, 70, "tier_for()", accent=True)
    o += text(350, 290, "first matching rule wins;", 9.5, 500, MUTED)
    o += text(350, 308, "unlisted tools need approval", 9.5, 500, MUTED)
    tiers = [("auto", "reads, handoff, refund up to $100", "runs now", 50),
             ("approve", "refund up to $1,000", "lead or manager", 150),
             ("manager", "refund over $1,000", "manager only", 250)]
    for i, (t, a, b, y) in enumerate(tiers):
        o += node(540, y, 220, 64, t, a, accent=(i == 0), size=12)
        o += text(780, y + 36, b, 10, 600, INK, anchor="start")
    o += path([(425, 190), (500, 190), (500, 82), (534, 82)], muted=True)
    o += path([(425, 190), (534, 190)], muted=True)
    o += path([(500, 190), (500, 282), (534, 282)], muted=True)
    o += f'<rect x="530" y="140" width="440" height="184" rx="8" fill="none" stroke="{WARN}" stroke-width="1.2" stroke-dasharray="5 4"/>'
    o += text(750, 342, "held in one queue · expire after 4 hours · nothing runs", 9.5, 600, WARN)
    o += store(240, 370, 220, 64, "Audit log", "every proposal and decision")
    o += path([(350, 350), (350, 364)], muted=True)
    return o + "</svg>"


@fig("fig37-2")
def f37_2():
    W, H = 1000, 380
    o = head(W, H)
    x0, x1 = 80, 960
    def X(h):
        return x0 + (h - 9) / (15 - 9) * (x1 - x0)
    o += f'<line x1="{x0}" y1="320" x2="{x1}" y2="320" stroke="{INK}" stroke-width="1.2"/>'
    for h in range(9, 16):
        o += f'<line x1="{X(h)}" y1="316" x2="{X(h)}" y2="324" stroke="{INK}" stroke-width="1.2"/>'
        o += text(X(h), 342, f"{h:02d}:00", 9, 500, MUTED, family=MONO)
    rows = [("order 140 · $18", 9.0, 9.0, "ran by policy", INK, None),
            ("#1 · $290 · lead", 9.14, 9.86, "dana approves after 95 s", ACCENT, None),
            ("#2 · $3,514 · manager", 9.28, 9.86, "dana refused · lee approves in 2 s", WARN, "rubber stamp"),
            ("#3 · $396 · lead", 9.42, 14.86, "expired at 14:52 · nothing ran", MUTED, None)]
    for i, (lab, a, b, note_, col, flag) in enumerate(rows):
        y = 50 + i * 64
        o += text(x0 - 10, y - 14, lab, 10, 600, INK, anchor="start")
        if a == b:
            o += dot(X(a), y + 6, 6, INK)
        else:
            o += f'<line x1="{X(a)}" y1="{y+6}" x2="{X(b)}" y2="{y+6}" stroke="{col}" stroke-width="3"/>'
            o += dot(X(a), y + 6, 5, col) + dot(X(b), y + 6, 6, col)
        tx = X(b) + 14 if X(b) < 700 else X(b) - 14
        o += text(tx, y + (10 if X(b) < 700 else -8), note_, 9.5, 500, col if col != MUTED else MUTED, anchor="start" if X(b) < 700 else "end")
        if flag:
            o += tag(X(b) + 14 + 300, y + 7, flag, WARN, 9)
    o += text(520, 372, "line = how long the customer waited for an answer", 9, 400, MUTED)
    return o + "</svg>"


@fig("fig37-3")
def f37_3():
    W, H = 1000, 300
    o = head(W, H)
    ents = [("16", "dana refused", "0f1f"), ("17", "lee approved #2", "55a9"),
            ("18", "system ran #2", "06f3"), ("19", "expired #3", "889a")]
    for i, (n, ev, h) in enumerate(ents):
        x = 30 + i * 240
        bad = i >= 2
        tampered = i == 2
        o += node(x, 60, 200, 110, "", accent=False, dashed=tampered)
        o += text(x + 14, 86, f"entry {n}", 10, 700, INK, anchor="start")
        o += text(x + 14, 110, ev if not tampered else "amount 3514 -> 351", 9.5, 500, WARN if tampered else INK, anchor="start")
        o += text(x + 14, 134, f"prev  {ents[i-1][2] if i else 'b39f'}...", 9, 500, MUTED, anchor="start", family=MONO)
        o += text(x + 14, 154, f"hash  {h}...", 9, 600, WARN if bad else ACCENT, anchor="start", family=MONO)
        if i < 3:
            o += path([(x + 200, 115), (x + 234, 115)], muted=not bad, accent=False)
    o += tag(610, 195, "edited", WARN, 9)
    o += text(500, 240, "each hash covers the entry and the hash before it:", 10, 500, INK)
    o += text(500, 262, "change entry 18 and every hash from 18 on stops matching", 10, 600, WARN)
    return o + "</svg>"


# ---------------------------------------------------------------- Part opener
@fig("open")
def f_open():
    W, H = 760, 150
    o = head(W, H).replace(f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>', "")
    o += node(10, 44, 110, 52, "Task", accent=True) + path([(120, 70), (160, 70)], accent=True)
    o += node(166, 44, 110, 52, "Agent", accent=True) + path([(276, 70), (320, 70)], accent=True)
    o += node(326, 44, 110, 52, "Tools", accent=True) + path([(436, 70), (480, 70)], accent=True)
    o += diamond(530, 70, 90, 60, "Gate", accent=True) + path([(575, 70), (615, 70)], accent=True)
    o += node(621, 44, 130, 52, "Done, logged", accent=True)
    o += path([(381, 96), (381, 124), (221, 124), (221, 102)], accent=True)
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
