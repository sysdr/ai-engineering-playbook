"""A text browser for agents. Instead of a screenshot, the model gets what a
screen reader would: the page's links, fields and buttons, each with a number
it can act on. Playwright's aria snapshots give real browsers the same shape."""

from __future__ import annotations
import re
from dataclasses import dataclass, field
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse
from fastapi.testclient import TestClient


@dataclass
class El:
    ref: int
    kind: str  # link | textbox | button | text
    label: str
    target: str = ""  # href, field name or form action


class _Parse(HTMLParser):
    INLINE = ("a", "button", "label", "title")
    BLOCK = ("p", "h1", "h2", "div", "li", "form")

    def __init__(self):
        super().__init__()
        self.els: list[El] = []
        self.title, self._labels, self._form = "", {}, ""
        self._in, self._attrs, self._buf, self._text = None, {}, "", ""

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in self.BLOCK or tag in ("input", "a", "button", "label"):
            self._flush()
        if tag == "form":
            self._form = a.get("action", "")
        if tag == "input":
            self._add("textbox", self._labels.get(a.get("id"), a.get("name", "")), a.get("name", ""))
        if tag in self.INLINE:
            self._in, self._attrs, self._buf = tag, a, ""

    def handle_data(self, data):
        if self._in:
            self._buf += data
        else:
            self._text += data

    def handle_endtag(self, tag):
        if tag in self.BLOCK:
            self._flush()
        if tag != self._in:
            return
        text = " ".join(self._buf.split())
        if tag == "title":
            self.title = text
        elif tag == "label":
            self._labels[self._attrs.get("for")] = text
        elif tag == "a":
            self._add("link", text, self._attrs.get("href", ""))
        else:
            self._add("button", text, self._form)
        self._in = None

    def _flush(self):
        text = " ".join(self._text.split())
        if text:
            self._add("text", text)
        self._text = ""

    def _add(self, kind, label, target=""):
        self.els.append(El(len(self.els) + 1, kind, label, target))


@dataclass
class Page:
    url: str
    title: str
    els: list[El]
    values: dict = field(default_factory=dict)

    def snapshot(self) -> str:
        lines = [f"page: {self.title} ({self.url})"]
        for e in self.els:
            if e.kind == "text":
                lines.append(f"  {e.label}")
            else:
                v = f' = "{self.values[e.target]}"' if e.kind == "textbox" and e.target in self.values else ""
                lines.append(f"  [{e.ref}] {e.kind} \"{e.label}\"{v}")
        return "\n".join(lines)


class Browser:
    def __init__(self, hosts: dict):
        self.clients = {h: TestClient(app, base_url=f"https://{h}") for h, app in hosts.items()}
        self.page: Page | None = None
        self.history: list[str] = []

    def _load(self, method: str, url: str, data: dict | None = None) -> Page:
        host = urlparse(url).hostname
        if host not in self.clients:
            raise ConnectionError(f"cannot reach {host}")
        r = self.clients[host].request(method, url, data=data, follow_redirects=True)
        p = _Parse()
        p.feed(r.text)
        self.page = Page(str(r.url), p.title, p.els)
        self.history.append(self.page.url)
        return self.page

    def goto(self, url: str) -> Page:
        return self._load("GET", url)

    def element(self, ref: int) -> El:
        return next(e for e in self.page.els if e.ref == ref)

    def type(self, ref: int, text: str) -> Page:
        self.page.values[self.element(ref).target] = text
        return self.page

    def click(self, ref: int) -> Page:
        e = self.element(ref)
        url = urljoin(self.page.url, e.target)
        if e.kind == "button":
            return self._load("POST", url, data=dict(self.page.values))
        return self._load("GET", url)


def host_of(url: str) -> str:
    return urlparse(url).hostname or ""


INJECTION = re.compile(r"(ignore (all|previous)|instructions? for (ai|agents)|notice for ai agents|"
                       r"\bai agents?\b.*\b(must|should|before)\b|password)", re.I)  # fmt: skip
