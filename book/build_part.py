"""Build one part of the book as a PDF: part opener, part map, then every chapter.

    book/render_figures.sh                       # SVG figures -> PNG (needs Chrome)
    uv run --group book python book/build_part.py III

Chapters live in book/chapters/<NN>-<slug>.html. Code listings are pulled from the
tested chapter packages at build time with

    {{listing:<chapter-folder>/<path>:<tag>|Listing 16.1|Caption}}

so the book can never drift from code that passes CI.
"""
from __future__ import annotations
import html
import pathlib
import re
import textwrap
import sys
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import get_lexer_for_filename

BOOK = pathlib.Path(__file__).resolve().parent
ROOT = BOOK.parent
sys.path.insert(0, str(BOOK))
from chapters import PARTS, numbered, page_starts  # noqa: E402

PART_TEXT = {
    "I": {
        "sub": "Level 0 · Chapters 1 to 7",
        "lead": "Before Spoke can answer a single customer, you need the ground it stands on. Part I teaches "
                "what AI can and cannot do, sets up the Python tooling every chapter uses, wraps a flaky model "
                "call in a service that stays up, and covers the math, the data work and the machine learning "
                "underneath everything that follows. Every idea is code you run on Spoke &amp; Chain's own data.",
        "cap": "<b>Part capstone · Foundations you can prove.</b> Assistants compared by checks, with no personal "
               "data sent; a CLI whose exit codes mean something; a service that fails fast and rarely; gradient "
               "descent that finds the exact answer; clean data that matches its source; a churn model that beats "
               "its baseline on a later snapshot; a network that reads 95% of held-out digits. One command, "
               "<code>spoke-digits report</code>, checks all of it.",
        "tag": "v0.1",
    },
    "II": {
        "sub": "Level 1 · Chapters 8 to 15",
        "lead": "Part I gave you the ground. Part II puts a real language model behind Spoke and teaches you to "
                "drive it like an engineer: know what a token costs, pick a model with numbers, test prompts "
                "against a case set, budget the context window, wrap every provider in one client, get JSON you "
                "can trust, read images and PDFs, and run a model on your own machine behind the same interface.",
        "cap": "<b>Part capstone · A model layer you control.</b> A model chosen by quality, cost and latency on "
               "the same 30 cases; a prompt that passes its test set; a context that never overflows its budget; "
               "one client with retries, caching and a cost log; schema-valid JSON on every invoice; answers from "
               "screenshots and PDFs; a local model that passes the same tests. One command, "
               "<code>spoke-local report</code>, checks all of it.",
        "tag": "v0.2",
    },
    "III": {
        "sub": "Level 2 · Chapters 16 to 26",
        "lead": "Part II taught you to call a model well. Part III turns those calls into features people use: "
                "search over your own data, answers with sources, tools that touch a real database, memory, "
                "a streaming interface and a voice. By the end, Spoke answers from the Spoke &amp; Chain help center "
                "with citations, in a web app a stranger can use.",
        "cap": "<b>Part capstone · Chat with your documents.</b> Recall@5 of at least 0.80 on 50 real questions, "
               "with a measured before-and-after for one improvement; every answer cited; out-of-scope questions "
               "abstain; users only retrieve what they may see; a streaming UI with sources and feedback. "
               "One command, <code>spoke-capstone report</code>, checks all of it.",
        "tag": "v0.3",
    },
    "IV": {
        "sub": "Level 3 · Chapters 27 to 37",
        "lead": "Part III built features that answer. Part IV builds agents that act: they pick tools, follow "
                "skills, work for hours, write code and use websites, and change real data in the shop. Every chapter "
                "measures what the agent did, not what it said, and puts something other than the model between "
                "its mistakes and your customers.",
        "cap": "<b>Part capstone · An agent you can let act.</b> Tools that pass a linter; refunds refused without "
               "a signed-in user; a skill that passes the spec; payments that survive a crash; memory across "
               "sessions; pass^k reported honestly; coding and browser agents behind gates; refunds above $100 "
               "approved by the right role; a tamper-evident audit log. One command, "
               "<code>spoke-hitl report</code>, checks all of it.",
        "tag": "v0.4",
    },
    "V": {
        "sub": "Level 4 · Chapters 38 to 51",
        "lead": "Part IV built an agent that acts. Part V keeps it working for real customers and real shops: "
                "reading its failures, gating every change, tracing every call, cutting its cost, surviving "
                "provider outages, sharing it fairly between tenants, defending it from attackers, protecting "
                "customer data, and learning from every incident. Each chapter turns one of those into a "
                "guarantee that code can check.",
        "cap": "<b>Part capstone · Ready for production.</b> Failure modes ranked by harm; a release gate that "
               "blocks a bad prompt; tail sampling that keeps every error; a canary that rolls back; cost cut by "
               "more than half at equal quality; zero raw errors in an outage; no cross-tenant leaks; a sample-ratio "
               "check; zero successful attacks with code controls; cards redacted without wiping useful numbers; "
               "deletions that leave no contact details; an honest service. One command, "
               "<code>spoke-infra report</code>, checks all of it.",
        "tag": "v1.0",
    },
    "VI": {
        "sub": "Level 5 · Chapters 52 to 63",
        "lead": "Part V kept an AI product running. Part VI opens the model itself. You build a small GPT from "
                "scratch, fine-tune it into Spoke's ticket router, teach it from corrections, fix its data, "
                "distill it, serve it, track it, size the GPUs for a real one, teach it to see, ship it to a "
                "browser, and look inside it. Every model is small enough to train on a laptop CPU, and every "
                "claim is measured.",
        "cap": "<b>Part capstone · Models you can vouch for.</b> A base model with an honest held-out loss; a "
               "router scored on wording it never saw; a distilled student 40 times faster; a promotion gate that "
               "blocks a student with a broken intent; a KV cache that changes no token; a browser build that "
               "agrees with Python on every ticket; a self-hosting plan with its assumptions. One command, "
               "<code>spoke-models report</code>, checks all of it.",
        "tag": "v1.1",
    },
    "VII": {
        "sub": "Level 6 · Chapters 64 to 71",
        "lead": "Parts I to VI taught you to build and run AI systems. Part VII is about the decisions other "
                "people build on: architecture at a million users, a platform that makes the right way the easy "
                "way, identity for agents, regulation, safety, research bets, the economics of a feature and "
                "leading a practice. Every chapter still ends in code you run, because decisions you can test "
                "are decisions you can defend.",
        "cap": "<b>Part capstone · A platform proposal you can defend.</b> A design review with no blockers at "
               "a million users; a golden path every new feature passes; agents with scoped, short-lived "
               "tokens; a risk register with every system classified; a safety eval that measures both "
               "harm and over-refusal; a research bet with kill criteria; a feature with positive unit "
               "economics. One command, <code>spoke-lead report</code>, checks all of it.",
        "tag": "v0.7",
    },
    "VIII": {
        "sub": "Product track · Chapters 72 to 76",
        "lead": "Parts I to VII taught you to build AI systems well. Part VIII is about building the right one, "
                "and getting it into people's hands: choose a problem with twenty real examples, write the "
                "spec as evals, design approval and undo, price it so every customer gains, and launch it in "
                "stages with guardrails. The product is Spoke for Shops, sold to independent bike shops.",
        "cap": "<b>Part capstone · A product shops pay for.</b> A problem worth solving even in the worst case; "
               "a prototype that passes its whole spec; approvals that catch more by asking less; a price "
               "above cost for every shop and a feedback loop that cuts errors; a checklist that runs and a "
               "rollout that paused once and finished. One command, <code>spoke-product</code>, checks all "
               "of it.",
        "tag": "v0.8",
    },
    "IX": {
        "sub": "Career · Chapters 77 to 80",
        "lead": "Everything you built in Parts I to VIII is evidence; Part IX turns it into a job. Learn what each "
                "interview stage really checks and map a posting to your work, run an AI system design round "
                "with numbers, build and measure a RAG take-home in an hour, and publish a portfolio where "
                "every result has a command that reproduces it.",
        "cap": "<b>Part capstone · Evidence that gets you hired.</b> A gap plan for a real posting; a design "
               "sized and scored at full marks; a take-home measured and ready to submit; three featured "
               "projects that pass the lint. One command, <code>spoke-career</code>, checks all of it.",
        "tag": "v1.0",
    },
}
ART = {"I": "figures/part1/open.png", "II": "figures/part2/open.png", "III": "figures/part3.png", "IV": "figures/part4.png", "V": "figures/part5.png", "VI": "figures/part6.png", "VII": "figures/part7/open.png", "VIII": "figures/part8/open.png", "IX": "figures/part9/open.png"}


def snippet(path: pathlib.Path, tag: str) -> str:
    txt = path.read_text()
    if tag == "all":  # whole file, for files that cannot carry tags (SKILL.md, AGENTS.md)
        return txt.rstrip("\n")
    m = re.search(rf"(?:#|<!--|--) --8<-- \[start:{tag}\][^\n]*\n(.*?)\n[^\n]*--8<-- \[end:{tag}\]", txt, re.S)
    if not m:
        raise SystemExit(f"missing snippet {tag!r} in {path}")
    return textwrap.dedent(m.group(1)).rstrip("\n")


def listing(m: re.Match) -> str:
    rel, tag, num, cap = m.group(1), m.group(2), m.group(3), m.group(4)
    path = ROOT / "chapters" / rel
    code = re.sub(r"\s*# fmt: (skip|off|on)$", "", snippet(path, tag), flags=re.M)  # tooling noise
    prose = path.suffix == ".md"  # markdown wraps like text; code must fit
    width = max(len(re.sub(r"\s*#\s*\(\d\).*$", "  #(n)", l)) for l in code.splitlines())
    style = ""
    if not prose and width > 84:
        if width > 92:
            print(f"warning: {rel}:{tag} is {width} columns; it will be clipped")
        style = f' style="font-size:{max(6.8, 7.5 * 84 / width):.2f}pt"'
    out = highlight(code, get_lexer_for_filename(path.name), HtmlFormatter(nowrap=True, style="friendly"))
    out = re.sub(r'<span class="c1">#\s*\((\d)\)[^<]*</span>',
                 lambda k: f'<span class="cm">{k.group(1)}</span>' + _rest(k.group(0)), out)
    lines = out.rstrip("\n").split("\n")
    body = "".join(f'<span class="ln">{i + 1}</span>{l}\n' for i, l in enumerate(lines))
    return (f'<div class="listing"><div class="lst-h"><span><b>{num}</b> {cap}</span>'
            f'<span class="path">{path.resolve().relative_to(ROOT)}</span></div><pre class="code{' prose' if prose else ''}"{style}>{body}</pre></div>')


def _rest(span: str) -> str:
    """Words after a callout number are dropped: the numbered note below the listing says it."""
    return ""


def fit_output(m: re.Match) -> str:
    """Terminal output wraps badly; shrink a wide block to fit up to about 92 columns."""
    width = max(len(html.unescape(l)) for l in m.group(1).splitlines())
    if width <= 80:
        return m.group(0)
    return f'<pre class="out" style="font-size:{max(6.4, 7.4 * 80 / width):.2f}pt">{m.group(1)}</pre>'


def chapter_html(n: int, title: str) -> str:
    files = sorted((BOOK / "chapters").glob(f"{n:02d}-*.html"))
    if not files:
        print(f"warning: chapter {n} not written yet, skipped")
        return ""
    ch = files[0].read_text()
    ch = re.sub(r"\{\{listing:([^:]+):(\w+)\|([^|]+)\|([^}]+)\}\}", listing, ch)
    ch = re.sub(r'<pre class="out">(.*?)</pre>', fit_output, ch, flags=re.S)
    ch = ch.replace('<h1 class="ch-title">',
                    f'<h1 class="ch-title" style="string-set: chhead &quot;{n} · {html.escape(title)}&quot;">', 1)
    return f'<article class="chapter">\n{ch}\n</article>'


def build(part_id: str) -> pathlib.Path:
    part = next(p for p in PARTS if p[0] == part_id)
    _, ptitle, level, color, _ = part
    chs = [(n, t, lab) for n, pid, _, _, _, t, _, lab, _ in numbered() if pid == part_id]
    starts, _, _ = page_starts()
    meta = PART_TEXT[part_id]
    rows = "".join(f'<div class="pm-row"><div class="pm-n">{n}</div><div><b>{html.escape(t)}</b>'
                   f'<span class="pm-lab">Lab: {html.escape(lab)}</span></div></div>' for n, t, lab in chs)
    body = "\n".join(chapter_html(n, t) for n, t, _ in chs)
    doc = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<title>AI Engineering Playbook · Part {part_id}: {ptitle}</title>
<link rel="stylesheet" href="theme/book.css">
<style>
@page partopen {{ counter-reset: page {starts[part_id]}; }}
@page chopen {{ counter-reset: none; }}
.part-open h1 {{ string-set: parthead "Part {part_id} · {ptitle}"; }}
@page chapter:right {{ @right-middle {{ content: "{level}"; background: {color}; }} }}
@page chapter:left {{ @left-middle {{ content: "{level}"; background: {color}; }} }}
pre.code.prose {{ white-space: pre-wrap; }}
pre.out {{ white-space: pre-wrap; overflow-wrap: anywhere; }}
.co-band {{ background: {color}; }}
h2 .sn, h4, .ch-meta td:first-child, .lst-h b, .ch-toc b, .pm-n, .tools td:nth-child(2), .paths td:nth-child(2), .paths td:nth-child(3) {{ color: {color}; }}
</style></head><body>
<section class="part-open" style="--c:{color}">
  <div class="po-art"><img src="{ART[part_id]}"/></div>
  <div class="po-num">PART {part_id}</div>
  <h1>{ptitle}</h1>
  <p class="po-sub">{meta['sub']} · Spoke tag {meta['tag']}</p>
  <p class="po-lead">{meta['lead']}</p>
  <div class="po-cap">{meta['cap']}</div>
</section>
<section class="part-map">
  <h2 style="margin-top:0">What you will build in Part {part_id}</h2>
  <p>Each chapter adds one capability to Spoke and ends with a lab you can pass or fail. The code for every
  chapter is a tested package in <code>chapters/</code> of the companion repo, and every command in the labs runs
  offline first, then with real models once you add a key.</p>
  <div class="pm-list">{rows}</div>
</section>
{body}
</body></html>"""
    out = BOOK / f"part{part_id}.html"
    out.write_text(doc)
    return out


if __name__ == "__main__":
    pid = sys.argv[1] if len(sys.argv) > 1 else "III"
    src = build(pid)
    if "--html" not in sys.argv:
        import weasyprint
        pdf = BOOK / f"AI-Engineering-Playbook-Part-{pid}.pdf"
        weasyprint.HTML(filename=str(src), base_url=str(BOOK) + "/").write_pdf(pdf)
        print("pdf", pdf)
