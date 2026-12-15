"""Tokens an agent carries when it acts for a customer: who, for whom, what, until when."""

from __future__ import annotations

import base64
import hashlib
import hmac
import json


class Denied(Exception):
    pass


def _b64(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).decode().rstrip("=")


def _unb64(s: str) -> bytes:
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


# --8<-- [start:issue]
def issue(key: bytes, user: str, agent: str, scopes: set[str], now: float,
          ttl: int = 300) -> str:
    claims = {"sub": user,                    # (1)
              "act": agent,                   # (2)
              "scope": sorted(scopes),
              "exp": now + ttl}               # (3)
    body = _b64(json.dumps(claims, sort_keys=True).encode())
    sig = _b64(hmac.new(key, body.encode(), hashlib.sha256).digest())
    return f"{body}.{sig}"


def verify(key: bytes, token: str, now: float) -> dict:
    body, _, sig = token.partition(".")
    good = _b64(hmac.new(key, body.encode(), hashlib.sha256).digest())
    if not hmac.compare_digest(sig, good):     # (4)
        raise Denied("bad signature")
    claims = json.loads(_unb64(body))
    if now >= claims["exp"]:
        raise Denied("token expired")
    return claims
# --8<-- [end:issue]
