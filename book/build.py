import re, html, sys
import pathlib
BOOK = pathlib.Path(__file__).resolve().parent
ROOT = BOOK.parent
sys.path.insert(0, str(BOOK))
from chapters import *
from pygments import highlight
from pygments.lexers import PythonLexer
from pygments.formatters import HtmlFormatter

SRC = str(ROOT / "chapters/ch19-rag/src/spoke_rag") + "/"
CHDIR = "ch19-rag"

def snippet(fname, tag):
    txt = open(SRC + fname).read()
    m = re.search(rf"# --8<-- \[start:{tag}\]\n(.*?)# --8<-- \[end:{tag}\]", txt, re.S)
    return m.group(1).rstrip("\n")

def listing(m):
    fname, tag = m.group(1), m.group(2)
    num, cap = m.group(3), m.group(4)
    code = snippet(fname, tag)
    out = highlight(code, PythonLexer(), HtmlFormatter(nowrap=True, style="friendly"))
    out = re.sub(r'<span class="c1"># \((\d)\)</span>', lambda k: f'<span class="cm">{k.group(1)}</span>', out)
    lines = out.rstrip("\n").split("\n")
    body = "".join(f'<span class="ln">{i+1}</span>{l}\n' for i, l in enumerate(lines))
    path = f"chapters/{CHDIR}/src/spoke_rag/{fname}"
    return (f'<div class="listing"><div class="lst-h"><span><b>{num}</b> {cap}</span><span class="path">{path}</span></div>'
            f'<pre class="code">{body}</pre></div>')

ch = open(BOOK / "chapters/19-rag.html").read()
ch = re.sub(r"\{\{listing:([\w.]+):(\w+)\|([^|]+)\|([^}]+)\}\}", listing, ch)

# ---------- Contents ----------
def toc():
    out = []
    parts, chs, p_end = page_starts()
    cur = None
    for n, pid, t, l, c, title, pages, lab, f in numbered():
        if pid != cur:
            cur = pid
            out.append(f'<div class="toc-part" style="--c:{c}"><span class="tp-l">{l}</span><span class="tp-t">Part {pid} · {t}</span><span class="pg">{parts[pid]}</span></div>')
        cls = ' sample' if n == 19 else ''
        out.append(f'<div class="toc-ch{cls}"><span class="tn">{n}</span><span class="tt">{html.escape(title)}</span><span class="dots"></span><span class="pg">{chs[n]}</span></div>')
    p = p_end
    out.append(f'<div class="toc-part" style="--c:#475569"><span class="tp-l">Sx</span><span class="tp-t">Part X · Specializations</span><span class="pg">{p}</span></div>')
    p += 2
    for i, (s, cap) in enumerate(SPECIAL):
        out.append(f'<div class="toc-ch"><span class="tn">S{i+1}</span><span class="tt">{html.escape(s)}</span><span class="dots"></span><span class="pg">{p}</span></div>')
        p += SPECIAL_PAGES
    out.append(f'<div class="toc-part" style="--c:#94A3B8"><span class="tp-l">A–I</span><span class="tp-t">Appendices</span><span class="pg">{p}</span></div>')
    for a, t, pg in APPENDICES:
        out.append(f'<div class="toc-ch"><span class="tn">{a}</span><span class="tt">{html.escape(t)}</span><span class="dots"></span><span class="pg">{p}</span></div>')
        p += pg
    out.append(f'<div class="toc-ch"><span class="tn"></span><span class="tt">Index</span><span class="dots"></span><span class="pg">{p}</span></div>')
    return "\n".join(out)

LEVELS = [(l, t, c) for _, t, l, c, _ in PARTS]
level_strip = "".join(f'<div style="background:{c}"><b>{l}</b></div>' for l, t, c in LEVELS)


doc = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>AI Engineering Playbook — Sample</title>
<link rel="stylesheet" href="theme/book.css"></head><body>

<section class="cover">
  <div class="cover-art"><img src="figures/cover.png"/></div>
  <div class="cover-text">
    <div class="cover-kicker">FROM FIRST PRINCIPLES TO PRODUCTION SYSTEMS</div>
    <h1>AI Engineering<br/>Playbook</h1>
    <p class="cover-sub">Build, measure and ship production AI systems: RAG, agents, evals, serving and the system-design judgment companies hire for. Tested code for every chapter on GitHub.</p>
  </div>
  <div class="cover-levels">{level_strip}</div>
  <div class="cover-foot">Sample edition · Cover, contents, Chapter 19 and the design system · December 2026</div>
</section>

<section class="front">
<h1 class="fm-title">How to read this book</h1>
<p class="lead">Find your row, start at its level, and stop at its target. Each part is one level and ends with a capstone that proves the skill. The coloured tab on every page edge tells you which level you are in.</p>
<table class="paths">
<thead><tr><th>You are</th><th>Start</th><th>Target</th><th>Study time</th><th>Stop when you can</th></tr></thead>
<tbody>
<tr><td>Curious beginner, student, non-technical professional</td><td>L0</td><td>L1</td><td>40–60 h</td><td>Use AI tools safely and explain how an LLM works</td></tr>
<tr><td>Product manager, designer, founder</td><td>L0</td><td>L2 + P</td><td>100–140 h</td><td>Prototype an AI feature, write its eval, price it</td></tr>
<tr><td>Fresher or junior engineer</td><td>L0</td><td>L3</td><td>200–260 h</td><td>Ship a RAG app and a tool-using agent</td></tr>
<tr><td>Mid-level software engineer</td><td>L1</td><td>L4</td><td>140–180 h</td><td>Run an AI feature in production with evals, tracing and cost control</td></tr>
<tr><td>Senior engineer, tech lead, architect</td><td>L2</td><td>L6</td><td>160–220 h</td><td>Design and govern an AI platform for a company</td></tr>
<tr><td>Data scientist or ML engineer moving to GenAI</td><td>L1</td><td>L5</td><td>100–140 h</td><td>Post-train, serve and evaluate your own model</td></tr>
</tbody></table>
<h2 class="fm-h2">One system, built across the book</h2>
<p>You meet <b>Spoke</b> in Chapter 2: a support assistant for Spoke &amp; Chain, a fictional bike shop. From Chapter 12 onward it grows from a script into a traced, evaluated, red-teamed production service. Every part ends at a git tag, so you can always check out the exact state a chapter starts from.</p>
<div class="tags">
 <div><b>v0.2</b><span>Part II</span>Prompted answers, structured output, cost meter</div>
 <div><b>v0.3</b><span>Part III</span>Grounded answers with citations, streaming UI</div>
 <div><b>v0.4</b><span>Part IV</span>Agent with MCP tools and approval gates</div>
 <div><b>v1.0</b><span>Part V</span>Eval-gated, traced, hardened, deployed</div>
</div>
<h2 class="fm-h2">Every chapter has the same shape</h2>
<div class="anatomy">
 <div><i>1</i>Why this matters</div><div><i>2</i>You are done when</div><div><i>3</i>The system you will build</div><div><i>4</i>Where it breaks</div>
 <div><i>5</i>Concepts + figures</div><div><i>6</i>Build it (tested code)</div><div><i>7</i>Running it in production</div><div><i>8</i>Lab + pass bar</div>
 <div><i>9</i>Pitfalls + tools</div><div><i>10</i>Interview lens</div><div><i>11</i>Checkpoint</div><div><i>12</i>Monday takeaway</div>
</div>
</section>

<section class="contents">
<h1 class="fm-title">Contents</h1>
<p class="toc-note">Planned page numbers from the page budget. The highlighted chapter is in this sample.</p>
<div class="toc">{toc()}</div>
</section>

<section class="part-open" style="--c:#0D9488">
  <div class="po-art"><img src="figures/part3.png"/></div>
  <div class="po-num">PART III</div>
  <h1>Building AI Applications</h1>
  <p class="po-sub">Level 2 · Chapters 16 to 26 · about 190 pages</p>
  <p class="po-lead">Part II taught you to call a model well. Part III turns those calls into features people use: answers grounded in your own data, tools, memory, a real interface and a voice. By the end, Spoke answers from the help centre with sources, in a streaming web app.</p>
  <div class="po-cap"><b>Part capstone · Chat with your documents.</b> Recall@5 measured on 50 questions with a before-and-after for one improvement; every answer cited; users only retrieve what they may see; streaming UI with sources and feedback.</div>
</section>

<section class="part-map">
  <h2 style="margin-top:0">What you will build in Part III</h2>
  <p>Each chapter adds one capability to Spoke. Together they take it from tag v0.2 to v0.3. Chapter 19, highlighted, is in this sample.</p>
  <div class="pm-list">{''.join(f'<div class="pm-row{" here" if i==3 else ""}"><div class="pm-n">{16+i}</div><div><b>{t}</b><span class="pm-lab">Lab: {lab}</span></div></div>' for i,(t,p,lab,f) in enumerate(PARTS[2][4]))}</div>
</section>

<article class="chapter">
{ch}
</article>

{open(BOOK / 'theme/design.html').read()}
</body></html>"""
open(BOOK / "sample.html", "w").write(doc)
print("html ok")
