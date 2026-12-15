"""`spoke-mcp serve` runs the server on :8029; `spoke-mcp token 86` prints a dev token;
`spoke-mcp demo` walks the auth flow in-process."""

from __future__ import annotations
import argparse


def main(argv=None):
    ap = argparse.ArgumentParser(prog="spoke-mcp")
    ap.add_argument("cmd", choices=["serve", "token", "demo"])
    ap.add_argument("customer", nargs="?", type=int, default=86)
    ap.add_argument("--write", action="store_true", help="add orders:write")
    a = ap.parse_args(argv)
    if a.cmd == "token":
        from .auth import issue_token

        scopes = ["orders:read"] + (["orders:write"] if a.write else [])
        print(issue_token(a.customer, scopes))
        return
    if a.cmd == "demo":
        from .demo import demo

        return demo()
    import uvicorn
    from .server import mcp

    uvicorn.run(mcp.streamable_http_app(), host="127.0.0.1", port=8029)
