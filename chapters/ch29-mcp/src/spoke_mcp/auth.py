"""Token checks for the MCP server. In production the tokens come from your
identity provider and you verify them with its published keys (JWKS). For the
lab, a tiny dev issuer signs tokens with a shared secret."""

from __future__ import annotations
import os
import time
import jwt
from mcp.server.auth.provider import AccessToken, TokenVerifier

ISSUER = "https://auth.spoke.example"
RESOURCE = os.getenv("SPOKE_MCP_URL", "http://127.0.0.1:8029/mcp")
SECRET = os.getenv("SPOKE_DEV_SECRET", "dev-only-secret-change-me-0123456789")


def issue_token(customer_id: int, scopes: list[str], ttl_s: int = 600) -> str:
    """Dev issuer: what your identity provider does after the user signs in."""
    now = int(time.time())
    claims = {"iss": ISSUER, "aud": RESOURCE, "sub": str(customer_id),
              "scope": " ".join(scopes), "iat": now, "exp": now + ttl_s}  # fmt: skip
    return jwt.encode(claims, SECRET, algorithm="HS256")


# --8<-- [start:verify]
class SpokeTokenVerifier(TokenVerifier):
    async def verify_token(self, token: str) -> AccessToken | None:
        try:
            claims = jwt.decode(
                token, SECRET, algorithms=["HS256"],  # (1) never accept "none"
                issuer=ISSUER, audience=RESOURCE,  # (2) minted for THIS server
                options={"require": ["exp", "sub", "aud"]},
            )  # fmt: skip
        except jwt.PyJWTError:
            return None  # (3) the SDK answers 401 with a WWW-Authenticate hint
        return AccessToken(
            token=token,
            client_id=claims.get("client_id", "spoke-app"),
            scopes=claims.get("scope", "").split(),
            expires_at=claims["exp"],
            resource=RESOURCE,
            subject=claims["sub"],
        )


# --8<-- [end:verify]
