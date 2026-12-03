import asyncio
import json
import time
import httpx2
import jwt
from mcp import Client
from mcp.client.streamable_http import streamable_http_client
from spoke_mcp import auth
from spoke_mcp.auth import RESOURCE, issue_token
from spoke_mcp.server import mcp

BASE = "http://127.0.0.1:8029"


def run(scenario):
    """Fresh app per test: the session manager runs once per app instance."""
    app = mcp.streamable_http_app()

    async def go():
        async with app.router.lifespan_context(app):
            def client(token=None):
                h = {"Authorization": f"Bearer {token}"} if token else {}
                return httpx2.AsyncClient(transport=httpx2.ASGITransport(app=app), base_url=BASE, headers=h)
            return await scenario(client)
    return asyncio.run(go())


async def call(hc, name, args):
    async with Client(streamable_http_client(RESOURCE, http_client=hc)) as c:
        res = await c.call_tool(name, args)
        return res.content[0].text, res.is_error


def test_metadata_and_401_without_token():
    async def s(client):
        hc = client()
        meta = await hc.get("/.well-known/oauth-protected-resource/mcp")
        r = await hc.post("/mcp", json={})
        return meta, r
    meta, r = run(s)
    assert meta.status_code == 200
    assert auth.ISSUER.rstrip("/") in json.dumps(meta.json()["authorization_servers"])
    assert r.status_code == 401 and "resource_metadata" in r.headers["www-authenticate"]


def test_read_token_reads_own_order():
    text, err = run(lambda client: call(client(issue_token(86, ["orders:read"])), "order_status", {"order_id": 193}))
    assert not err and json.loads(text)["status"] == "delivered"


def test_other_customers_order_looks_missing():
    text, err = run(lambda client: call(client(issue_token(86, ["orders:read"])), "order_status", {"order_id": 90}))
    assert "delivered" not in text


def test_refund_needs_write_scope():
    text, err = run(lambda client: call(client(issue_token(86, ["orders:read"])), "request_refund",
                                        {"order_id": 193, "reason": "fit"}))
    assert err and "orders:write" in text


def test_bad_tokens_rejected():
    now = int(time.time())
    expired = issue_token(86, ["orders:read"], ttl_s=-60)
    wrong_aud = jwt.encode({"iss": auth.ISSUER, "aud": "https://other.example/mcp", "sub": "86",
                            "scope": "orders:read", "exp": now + 600}, auth.SECRET, algorithm="HS256")
    unsigned = jwt.encode({"iss": auth.ISSUER, "aud": RESOURCE, "sub": "86", "scope": "orders:read",
                           "exp": now + 600}, None, algorithm="none")

    async def s(client):
        return [(await client(t).post("/mcp", json={})).status_code for t in (expired, wrong_aud, unsigned)]
    assert run(s) == [401, 401, 401]


def test_in_memory_client_has_no_identity():
    async def s():
        async with Client(mcp) as c:
            res = await c.call_tool("order_status", {"order_id": 193})
            return res.content[0].text, res.is_error
    text, err = asyncio.run(s())
    assert err and "orders:read" in text


def test_write_token_can_refund():
    tok = issue_token(86, ["orders:read", "orders:write"])
    text, err = run(lambda client: call(client(tok), "request_refund", {"order_id": 193, "reason": "fit"}))
    assert not err and "193" in text
