"""Build the whole book as one PDF: cover, front matter, contents with real page
numbers, and every written part with continuous page numbers.

    uv run --group book python book/build_book.py          # -> book/The-AI-Engineering-Playbook.pdf
    uv run --group book python book/build_book.py --html   # HTML only
"""
import html
import pathlib
import sys

BOOK = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(BOOK))
from build_part import ART, PART_TEXT, chapter_html  # noqa: E402
from chapters import PARTS, numbered  # noqa: E402

TITLE = "The AI Engineering Playbook"
SUBTITLE = "Building Production LLM Systems That Work"
WRITTEN = [pid for pid in PART_TEXT]  # parts with chapters on disk, in order


def esc(s: str) -> str:
    return html.escape(s, quote=False)


def contents() -> str:
    out, cur = [], None
    for n, pid, ptitle, level, color, title, *_ in numbered():
        if pid != cur:
            cur = pid
            pg = (f'<a class="pg" href="#part-{pid}"></a>' if pid in WRITTEN
                  else '<span class="pg soon">forthcoming</span>')
            out.append(f'<div class="toc-part" style="--c:{color}"><span class="tp-l">{level}</span>'
                       f'<span class="tp-t">Part {pid} · {esc(ptitle)}</span>{pg}</div>')
        if pid in WRITTEN:
            out.append(f'<div class="toc-ch"><span class="tn">{n}</span><span class="tt">{esc(title)}</span>'
                       f'<a class="pg" href="#ch-{n}"></a></div>')
        else:
            out.append(f'<div class="toc-ch soon"><span class="tn">{n}</span><span class="tt">{esc(title)}</span></div>')
    return "\n".join(out)


def part_css(pid: str, level: str, color: str) -> str:
    s = f".p{pid}"
    return f"""
{s} .chapter {{ page: ch{pid}; }}
@page ch{pid}:right {{ @right-middle {{ content: "{level}"; background: {color}; }} }}
@page ch{pid}:left {{ @left-middle {{ content: "{level}"; background: {color}; }} }}
{s} .co-band {{ background: {color}; }}
{s} h2 .sn, {s} h4, {s} .ch-meta td:first-child, {s} .lst-h b, {s} .ch-toc b, {s} .pm-n,
{s} .tools td:nth-child(2) {{ color: {color}; }}"""


def part_html(pid: str) -> str:
    _, ptitle, level, color, _ = next(p for p in PARTS if p[0] == pid)
    meta = PART_TEXT[pid]
    chs = [(n, t, lab) for n, p, _, _, _, t, _, lab, _ in numbered() if p == pid]
    rows = "".join(f'<div class="pm-row"><div class="pm-n">{n}</div><div><b>{esc(t)}</b>'
                   f'<span class="pm-lab">Lab: {esc(lab)}</span></div></div>' for n, t, lab in chs)
    body = "\n".join(chapter_html(n, t).replace('<article class="chapter">', f'<article class="chapter" id="ch-{n}">', 1)
                     for n, t, _ in chs)
    return f"""<div class="p{pid}">
<section class="part-open" id="part-{pid}" style="--c:{color}">
  <div class="po-art"><img src="{ART[pid]}"/></div>
  <div class="po-num">PART {pid}</div>
  <h1 style="string-set: parthead &quot;Part {pid} · {esc(ptitle)}&quot;">{esc(ptitle)}</h1>
  <p class="po-sub">{meta['sub']} · Spoke tag {meta['tag']}</p>
  <p class="po-lead">{meta['lead']}</p>
  <div class="po-cap">{meta['cap']}</div>
</section>
<section class="part-map" style="--c:{color}">
  <h2 style="margin-top:0">What you will build in Part {pid}</h2>
  <p>Each chapter adds one capability to Spoke and ends with a lab you can pass or fail. The code for every
  chapter is a tested package in <code>chapters/</code> of the companion repo, and every lab command runs
  offline first.</p>
  <div class="pm-list">{rows}</div>
</section>
{body}
</div>"""


def build() -> pathlib.Path:
    levels = "".join(f'<div style="background:{c}"></div>' for _, _, lv, c, _ in PARTS)
    written = [(pid, t) for pid, t, *_ in PARTS if pid in WRITTEN]
    nums = [n for n, pid, *_ in numbered() if pid in WRITTEN]
    first, last = nums[0], nums[-1]
    css = "".join(part_css(pid, lv, c) for pid, _, lv, c, _ in PARTS if pid in WRITTEN)
    doc = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<title>{TITLE}: {SUBTITLE}</title>
<meta name="author" content="AI Engineering Playbook">
<link rel="stylesheet" href="theme/book.css">
<style>
@page partopen {{ counter-reset: none; }}
@page chopen {{ counter-reset: none; }}
@page body1 {{ counter-reset: page 1; @top-right{{content:none}} @top-left{{content:none}}
  @bottom-right{{content:none}} @bottom-left{{content:none}} }}
@page front {{ @top-right{{content:none}} @top-left{{content:none}} }}
@page front:left {{ @bottom-left {{ content: counter(page, lower-roman); }} }}
@page front:right {{ @bottom-right {{ content: counter(page, lower-roman); }} }}
@page front:first {{ counter-reset: page 1; }}
@page titlepage {{ @top-right{{content:none}} @top-left{{content:none}} @bottom-right{{content:none}} @bottom-left{{content:none}} }}
@page titlepage:left {{ @bottom-left{{content:none}} @top-left{{content:none}} }}
@page titlepage:right {{ @bottom-right{{content:none}} @top-right{{content:none}} }}
@page body1:right {{ @bottom-right{{content:none}} @top-right{{content:none}} }}
@page front:left {{ @top-left{{content:none}} }}
@page front:right {{ @top-right{{content:none}} }}
.titlepage {{ page: titlepage; break-before: page; padding-top: 2.2in; }}
.titlepage h1 {{ font: 700 30pt/34pt 'IBM Plex Sans'; margin: 0; color:#0F172A; }}
.titlepage .sub {{ font: 400 15pt/20pt 'IBM Plex Sans'; color:#334155; margin-top: 10pt; }}
.titlepage .ed {{ font: 500 9pt 'IBM Plex Mono'; color:#64748B; margin-top: 30pt; letter-spacing: .04em; }}
.copyright {{ page: titlepage; break-before: page; padding-top: 5.4in; font: 400 7.8pt/11.5pt 'IBM Plex Sans'; color:#475569; }}
.copyright p {{ margin: 0 0 6pt; }}
.fm {{ page: front; break-before: right; }}
.fm + .fm {{ break-before: page; }}
.contents {{ page: front; break-before: right; }}
.toc-ch.soon {{ color:#94A3B8; }}
.toc-ch.soon .tn {{ color:#CBD5E1; }}
.pg.soon {{ font: 500 7pt 'IBM Plex Sans'; color:#94A3B8; }}
a.pg {{ text-decoration: none; }}
a.pg::after {{ content: target-counter(attr(href url), page); }}
.p{written[0][0]} .part-open {{ page: body1; }}
.cover {{ background: #FFFFFF; }}
.cover h1 {{ font-size: 40pt; line-height: 43pt; color:#0F172A; }}
.cover .cover-kicker {{ color:#2563EB; }}
.cover .cover-sub {{ color:#475569; }}
.cover .cover-sub b {{ color:#0F172A; font-weight: 600; }}
.cover .cover-art {{ top: 3.35in; left: 0.55in; width: 6.1in; }}
.cover .cover-levels {{ bottom: 0.55in; }}
.cover .cover-levels div {{ height: 7pt; border: 0; }}
pre.code.prose {{ white-space: pre-wrap; }}
pre.out {{ white-space: pre-wrap; overflow-wrap: anywhere; }}
{css}
</style></head><body>

<section class="cover">
  <div class="cover-art"><img src="figures/cover-book.png"/></div>
  <div class="cover-text">
    <div class="cover-kicker">FROM FIRST PRINCIPLES TO PRODUCTION SYSTEMS</div>
    <h1>The AI Engineering<br/>Playbook</h1>
    <p class="cover-sub"><b>{SUBTITLE}.</b> Retrieval, agents, evals, production operations and the models
    themselves, built one tested chapter at a time around a single system you can run.</p>
  </div>
  <div class="cover-levels">{levels}</div>
</section>

<section class="titlepage">
  <h1>{TITLE}</h1>
  <div class="sub">{SUBTITLE}</div>
</section>

<section class="copyright">
  <p><b>{TITLE}: {SUBTITLE}</b></p>
  <p>First published December 2026. This volume contains all nine parts, Chapters {first} to {last}.</p>
  <p>Companion code: github.com/sysdr/ai-engineering-playbook. Every listing in this book is pulled from that
  repository at build time, and every chapter’s tests run in continuous integration without model keys.</p>
  <p>Spoke &amp; Chain is a fictional bike shop. Products, customers, orders and tickets in the examples are
  invented. Product and company names mentioned are the property of their owners and are used only to
  identify them. Prices, model names and tool versions are as checked in December 2026.</p>
  <p>Set in IBM Plex Sans, Source Serif 4 and IBM Plex Mono.</p>
</section>

<section class="fm">
<h1 class="fm-title">How to read this book</h1>
<p class="lead">Each part is one level of skill and ends with a capstone you can run. Find your row, start at its
level, and stop at its target. The colored tab on the edge of every page tells you which level you are in.</p>
<table class="paths">
<thead><tr><th>You are</th><th>Start</th><th>Target</th><th>Stop when you can</th></tr></thead>
<tbody>
<tr><td>Product manager, designer, founder</td><td>L2</td><td>L2 + P</td><td>Prototype an AI feature, write its eval and price it</td></tr>
<tr><td>Junior engineer</td><td>L2</td><td>L3</td><td>Ship a RAG app and a tool-using agent</td></tr>
<tr><td>Mid-level software engineer</td><td>L2</td><td>L4</td><td>Run an AI feature in production with evals, tracing and cost control</td></tr>
<tr><td>Senior engineer, tech lead</td><td>L3</td><td>L6</td><td>Design and govern an AI platform for a company</td></tr>
<tr><td>Data scientist or ML engineer moving to LLMs</td><td>L2</td><td>L5</td><td>Fine-tune, serve, evaluate and inspect your own model</td></tr>
<tr><td>Student or career changer</td><td>L0</td><td>L3 + C</td><td>Build a RAG app and an agent, measure them and get hired</td></tr>
</tbody></table>
<h2 class="fm-h2">One system, built across the book</h2>
<p>Every chapter works on <b>Spoke</b>, the support assistant for Spoke &amp; Chain, a fictional bike shop. It
grows from a search box into a grounded assistant, then an agent that acts, then a production service, and
a set of models you trained yourself, a platform, a product other shops pay for and, last, the evidence that
gets you hired. Each part ends at a numbered release of Spoke.</p>
<div class="tags">
 <div><b>v0.1</b><span>Part I</span>Foundations: a tested Python service and a first model</div>
 <div><b>v0.2</b><span>Part II</span>A model layer you control, with a test set</div>
 <div><b>v0.3</b><span>Part III</span>Grounded answers with citations, streaming UI</div>
 <div><b>v0.4</b><span>Part IV</span>An agent that acts, behind approval gates</div>
 <div><b>v1.0</b><span>Part V</span>Eval-gated, traced, hardened, deployed</div>
 <div><b>v1.1</b><span>Part VI</span>Its own models: trained, tuned, distilled, served</div>
 <div><b>v1.2</b><span>Part VII</span>A platform proposal: architecture, identity, governance, economics</div>
 <div><b>v1.3</b><span>Part VIII</span>Spoke for Shops: a product launched to forty shops</div>
 <div><b>v1.4</b><span>Part IX</span>Your portfolio: the evidence that gets you hired</div>
</div>
<h2 class="fm-h2">Every chapter has the same shape</h2>
<div class="anatomy">
 <div><i>1</i>Why this matters</div><div><i>2</i>You are done when</div><div><i>3</i>Concepts and figures</div><div><i>4</i>Tested code listings</div>
 <div><i>5</i>Measured results</div><div><i>6</i>In the wild</div><div><i>7</i>Lab and pass bar</div><div><i>8</i>Pitfalls and tools</div>
 <div><i>9</i>Interview lens</div><div><i>10</i>Checkpoint</div><div><i>11</i>Mini-project</div><div><i>12</i>Monday takeaway</div>
</div>
<h2 class="fm-h2">Running the code</h2>
<p>Clone the companion repository, install <code>uv</code>, and run <code>uv sync --all-packages --group dev</code>.
Every lab runs offline first, with stand-ins that play the model, so the numbers in the book are reproducible.
Add a provider key to run the same code against a real model. Part VI needs no key at all: its models are
small enough to train on one CPU core.</p>
</section>

<section class="contents">
<h1 class="fm-title">Contents</h1>
<div class="toc">{contents()}</div>
</section>

{"".join(part_html(pid) for pid, _ in written)}
</body></html>"""
    out = BOOK / "book.html"
    out.write_text(doc)
    return out


if __name__ == "__main__":
    src = build()
    if "--html" not in sys.argv:
        import weasyprint
        pdf = BOOK / "The-AI-Engineering-Playbook.pdf"
        weasyprint.HTML(filename=str(src), base_url=str(BOOK) + "/").write_pdf(pdf)
        print("pdf", pdf)
