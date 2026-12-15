"""Turn HTML into the same Markdown shape as the help center, keeping headings and tables."""

from __future__ import annotations
from html.parser import HTMLParser


class _ToMarkdown(HTMLParser):
    BLOCK = {"p", "li", "h1", "h2", "h3", "tr"}

    def __init__(self):
        super().__init__()
        self.out: list[str] = []
        self.buf: list[str] = []
        self.row: list[str] = []
        self.skip = 0
        self.table_rows = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "nav", "footer"):
            self.skip += 1
        if tag == "table":
            self.table_rows = 0

    def handle_endtag(self, tag):
        if tag in ("script", "style", "nav", "footer"):
            self.skip -= 1
            return
        text = " ".join("".join(self.buf).split())
        if tag in ("td", "th"):
            self.row.append(text)
            self.buf = []
        elif tag == "tr":
            self.out.append("| " + " | ".join(self.row) + " |")
            if self.table_rows == 0:
                self.out.append("|" + " --- |" * len(self.row))
            self.table_rows += 1
            self.row = []
        elif tag == "table":
            self.out.append("")
        elif tag in ("h1", "h2", "h3") and text:
            self.out += ["#" * int(tag[1]) + " " + text, ""]
            self.buf = []
        elif tag == "li" and text:
            self.out.append("- " + text)
            self.buf = []
        elif tag == "p" and text:
            self.out += [text, ""]
            self.buf = []
        elif tag in ("ul", "ol"):
            self.out.append("")

    def handle_data(self, data):
        if not self.skip:
            self.buf.append(data)


def html_to_markdown(html: str) -> str:
    p = _ToMarkdown()
    p.feed(html)
    return "\n".join(p.out).strip() + "\n"
