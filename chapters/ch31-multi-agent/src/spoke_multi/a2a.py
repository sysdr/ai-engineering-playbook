"""Spoke's warranty desk as an A2A v1.0 agent (JSON-RPC binding). Another
company's agent, say a frame maker's, can find it from its card and hand it work.

This is the protocol by hand, small enough to read in one sitting. In production
use the official a2a-sdk, which also does streaming, push and gRPC."""

from __future__ import annotations
import re
import uuid
from fastapi import FastAPI, Request

BASE = "http://127.0.0.1:8031"

# --8<-- [start:card]
CARD = {
    "name": "Spoke & Chain warranty desk",
    "description": "Opens and tracks warranty claims for Spoke & Chain house-brand bikes.",
    "version": "1.2.0",
    "provider": {"organization": "Spoke & Chain", "url": "https://spoke.example"},
    "supportedInterfaces": [  # (1) where and how to talk to it
        {"url": f"{BASE}/a2a", "protocolBinding": "JSONRPC", "protocolVersion": "1.0"}
    ],
    "capabilities": {"streaming": False, "pushNotifications": False},
    "defaultInputModes": ["text/plain"],
    "defaultOutputModes": ["text/plain", "application/json"],
    "skills": [  # (2) what it is for, written for other agents to match on
        {
            "id": "open-claim",
            "name": "Open a warranty claim",
            "description": "Start a claim for a cracked frame or failed part. Needs the "
            "order number and the frame serial number.",
            "tags": ["warranty", "frame", "claim"],
            "examples": ["Frame crack on order 193, serial SC-77120"],
        }
    ],
    "securitySchemes": {"bearer": {"httpAuthSecurityScheme": {"scheme": "Bearer"}}},
}
# --8<-- [end:card]

TASKS: dict[str, dict] = {}
app = FastAPI()


@app.get("/.well-known/agent-card.json")
def card():
    return CARD


def _text(message: dict) -> str:
    return " ".join(p.get("text", "") for p in message.get("parts", []))


def _reply(text: str) -> dict:
    return {"role": "ROLE_AGENT", "messageId": str(uuid.uuid4()), "parts": [{"text": text}]}


# --8<-- [start:task]
def handle(message: dict) -> dict:
    task = TASKS.get(message.get("taskId", "")) or {
        "id": str(uuid.uuid4()), "contextId": str(uuid.uuid4()),
        "history": [], "artifacts": [], "facts": {},
    }  # fmt: skip
    done = ("COMPLETED", "FAILED", "CANCELED", "REJECTED")
    if task.get("status", {}).get("state", "").endswith(done):
        raise ValueError("UnsupportedOperationError: task is already finished")
    task["history"].append(message)
    text = _text(message)
    if m := re.search(r"order\s*#?(\d+)", text, re.I):
        task["facts"]["order"] = int(m.group(1))
    if m := re.search(r"\bSC-\d{5}\b", text):
        task["facts"]["serial"] = m.group(0)
    missing = [k for k in ("order", "serial") if k not in task["facts"]]
    if missing:  # (1) ask, don't guess: the task waits for the caller
        say = f"Please send the {' and '.join(missing)}."
        state = "TASK_STATE_INPUT_REQUIRED"
    else:
        say = "Claim opened; service replies in 2 business days."
        state = "TASK_STATE_COMPLETED"
        claim = {"claim": f"WC-{task['facts']['order']}", **task["facts"]}
        task["artifacts"] = [{"artifactId": str(uuid.uuid4()), "name": "claim",
                              "parts": [{"data": claim}]}]  # (2) the result
    task["status"] = {"state": state, "message": _reply(say)}
    TASKS[task["id"]] = task
    return {k: v for k, v in task.items() if k != "facts"}


# --8<-- [end:task]


@app.post("/a2a")
async def rpc(req: Request):
    body = await req.json()
    rid = body.get("id")
    if req.headers.get("A2A-Version", "0.3") != "1.0":
        return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32009, "message": "VersionNotSupportedError"}}
    try:
        if body["method"] == "SendMessage":
            return {"jsonrpc": "2.0", "id": rid, "result": {"task": handle(body["params"]["message"])}}
        if body["method"] == "GetTask":
            t = TASKS[body["params"]["id"]]
            return {"jsonrpc": "2.0", "id": rid, "result": {k: v for k, v in t.items() if k != "facts"}}
        return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": "Method not found"}}
    except (KeyError, ValueError) as e:
        return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32004, "message": str(e)}}


# --8<-- [start:client]
def send(http, text: str, task_id: str | None = None) -> dict:
    """A calling agent: read the card, pick an interface, send a message."""
    card = http.get("/.well-known/agent-card.json").json()
    iface = next(i for i in card["supportedInterfaces"]
                 if i["protocolBinding"] == "JSONRPC" and i["protocolVersion"] == "1.0")  # fmt: skip
    msg = {"role": "ROLE_USER", "messageId": str(uuid.uuid4()), "parts": [{"text": text}]}
    if task_id:
        msg["taskId"] = task_id  # (1) continue the same task
    body = {"jsonrpc": "2.0", "id": 1, "method": "SendMessage", "params": {"message": msg}}
    r = http.post(iface["url"], json=body, headers={"A2A-Version": "1.0"})
    return r.json()


# --8<-- [end:client]
