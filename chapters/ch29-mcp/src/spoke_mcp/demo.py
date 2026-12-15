"""`spoke-mcp demo`: the whole auth story in-process, no ports, no keys."""

from __future__ import annotations
import asyncio
import json
import httpx2
from mcp import Client
from mcp.client.streamable_http import streamable_http_client
from .auth import RESOURCE, issue_token
from .server import mcp


async def _walk():
    app = mcp.streamable_http_app()
    async with app.router.lifespan_context(app):
        def hc(tok=None):
            h = {"Authorization": f"Bearer {tok}"} if tok else {}
            return httpx2.AsyncClient(transport=httpx2.ASGITransport(app=app),
                                      base_url="http://127.0.0.1:8029", headers=h)  # fmt: skip

        r = await hc().post("/mcp", json={})
        print(f"1. no token            -> {r.status_code}  {r.headers['www-authenticate'][:70]}...")
        meta = (await hc().get("/.well-known/oauth-protected-resource/mcp")).json()
        print(f"2. resource metadata   -> sign in at {meta['authorization_servers'][0]}")
        cases = [
            ("3. read token, own order", ["orders:read"], "order_status", {"order_id": 193}),
            ("4. read token, order 90 ", ["orders:read"], "order_status", {"order_id": 90}),
            ("5. read token, refund   ", ["orders:read"], "request_refund", {"order_id": 193, "reason": "fit"}),
            ("6. write token, refund  ", ["orders:read", "orders:write"], "request_refund",
             {"order_id": 193, "reason": "fit"}),
        ]  # fmt: skip
        for label, scopes, name, args in cases:
            async with Client(streamable_http_client(RESOURCE, http_client=hc(issue_token(86, scopes)))) as c:
                res = await c.call_tool(name, args)
                text = res.content[0].text
                try:
                    text = json.dumps(json.loads(text))
                except ValueError:
                    pass
                print(f"{label} -> {'ERROR ' if res.is_error else ''}{text[:80]}")


def demo():
    import logging

    logging.disable(logging.ERROR)
    asyncio.run(_walk())
