"""The Spoke order API as an MCP server. Any MCP client (Claude, an IDE, your own
agent) can now look up and change orders, but only for the user who signed in."""

from __future__ import annotations
import json
from pydantic import AnyHttpUrl
from mcp.server import MCPServer
from mcp.server.auth.middleware.auth_context import get_access_token
from mcp.server.auth.settings import AuthSettings
from mcp.server.mcpserver.exceptions import ToolError
from spoke_agents.shop import Session, make_tools
from .auth import ISSUER, RESOURCE, SpokeTokenVerifier

mcp = MCPServer(
    "spoke-orders",
    instructions="Orders for the signed-in Spoke & Chain customer.",
    token_verifier=SpokeTokenVerifier(),
    auth=AuthSettings(
        issuer_url=AnyHttpUrl(ISSUER),
        resource_server_url=AnyHttpUrl(RESOURCE),
        required_scopes=["orders:read"],
        validate_token_resource=True,
    ),
)


class NotAllowed(ToolError):
    """Shown to the client as the tool's error message."""


# --8<-- [start:tools]
def _caller(scope: str) -> int:
    token = get_access_token()
    if token is None or scope not in token.scopes:  # (1) per-tool scope
        raise NotAllowed(f"this tool needs the {scope} scope")
    return int(token.subject)  # (2) who is asking comes from the token


def _shop(customer_id: int):
    return make_tools(Session(customer_id))


@mcp.tool()
def order_status(order_id: int) -> dict:
    """Look up one of the signed-in customer's orders: status, date and items."""
    tools = _shop(_caller("orders:read"))
    return json.loads(json.dumps(tools["order_status"](order_id=order_id)))


@mcp.tool()
def request_refund(order_id: int, reason: str) -> dict:
    """Start a refund for a delivered order inside its return window.
    Only call after the customer clearly asked for a refund."""
    tools = _shop(_caller("orders:write"))  # (3) writing needs more than reading
    return tools["request_refund"](order_id=order_id, reason=reason)


# --8<-- [end:tools]
