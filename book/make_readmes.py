"""Regenerate chapter READMEs from the chapter HTML.

    python book/make_readmes.py 52 63     # chapters 52 to 63
"""
import html
import pathlib
import re
import sys

BOOK = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(BOOK))
from chapters import numbered  # noqa: E402

NOTE = {"II": "Everything runs offline: model calls go to simulated models through playbook.llm, so the "
              "numbers in the book are reproducible. Where a command takes --live, add it with an API key to measure real models.",
        "VI": "Everything runs offline on one CPU core, with NumPy only, so the numbers in the book are "
              "reproducible on a laptop. No model key is needed.",
        "VII": "Everything runs offline and makes no model calls. The inputs are named assumptions: "
               "change them and rerun to see which decisions move.",
        "VIII": "Everything runs offline: model calls go to simulated models through playbook.llm, and "
                "the inputs are named assumptions you are meant to change.",
        "IX": "Everything runs offline. The checkers read files you write, so the numbers are your own."}


def text(s: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", s)).strip()


def readme(n, pid, ptitle, level, title, folder) -> str:
    ch = next((BOOK / "chapters").glob(f"{n:02d}-*.html")).read_text()
    promise = text(re.search(r'<p class="ch-promise">(.*?)</p>', ch, re.S).group(1))
    lab = re.search(r'<ol class="steps">(.*?)</ol>', ch, re.S).group(1)
    cmds = []
    for c in re.findall(r"<code>(uv run [^<]*)</code>", lab):
        c = html.unescape(c)
        if c not in cmds:
            cmds.append(c)
    if "uv run pytest chapters -q" not in cmds:
        cmds.append("uv run pytest chapters -q")
    rows = []
    for rel, tag, num, cap in re.findall(r"\{\{listing:([^:]+):(\w+)\|Listing ([\d.]+)\|([^}]*)\}\}", ch):
        rows.append(f"| `{rel.split('/', 1)[1]}` | {num} | {text(cap)} |")
    bar = text(re.search(r'<div class="lab-pass"><b>Pass bar:</b>(.*?)</div>', ch, re.S).group(1))
    return "\n".join([
        f"# Chapter {n}: {title}", "",
        f"{f'Part {pid}'}, {ptitle} ({level}). Status: code, tests and chapter text done.", "",
        promise, "", NOTE.get(pid, ""), "",
        "```bash", *cmds, "```", "",
        "| File | Listing | What it shows |", "| --- | --- | --- |", *rows, "",
        "Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,",
        "so the code in the book is the code that the tests run.", "",
        f"**Pass bar for the lab:** {bar}", ""])


if __name__ == "__main__":
    lo, hi = int(sys.argv[1]), int(sys.argv[2])
    for n, pid, ptitle, level, color, title, pages, lab, folder in numbered():
        if lo <= n <= hi:
            path = BOOK.parent / "chapters" / folder / "README.md"
            path.write_text(readme(n, pid, ptitle, level, title, folder))
            print("wrote", path.relative_to(BOOK.parent))
