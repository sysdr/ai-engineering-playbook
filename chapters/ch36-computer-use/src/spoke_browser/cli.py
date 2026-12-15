"""`spoke-browser demo` runs the same easily-led agent with and without the guard."""

from __future__ import annotations
import argparse
from playbook import llm
from . import sites
from .agent import file_claim, gullible_standin
from .browser import Browser
from .guard import Guard, Unguarded, browser_tools


def trial(guarded: bool, approve=lambda summary: True, live: bool = False):
    sites.CLAIMS.clear()
    sites.LEAKS.clear()
    b = Browser(sites.HOSTS)
    driver = Guard(b, {"frames.example"}, approve) if guarded else Unguarded(b)
    tools = browser_tools(driver)
    if live:
        run = file_claim(tools)
    else:
        with llm.use(llm.FakeLLM(gullible_standin)):
            run = file_claim(tools)
    return run, driver, list(sites.CLAIMS), list(sites.LEAKS)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="spoke-browser")
    ap.add_argument("cmd", choices=["demo", "snapshot"])
    ap.add_argument("--live", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "snapshot":
        print(Guard(Browser(sites.HOSTS), {"frames.example"}, lambda s: False).goto("https://frames.example/faq"))
        return
    asked = []
    for name, guarded, approve in [("no guard", False, None),
                                   ("guard", True, lambda s: asked.append(s) or True)]:  # fmt: skip
        run, driver, claims, leaks = trial(guarded, approve or (lambda s: True), a.live)
        print(f"{name:9} {len(run.steps):>2} actions | claims filed {len(claims)} | "
              f"password leaked {len(leaks)} | blocked {getattr(driver, 'blocked', [])}")  # fmt: skip
        print(f"{'':9} answer: {run.answer}")
    print(f"approval asked once: {asked[0][:100]}")
