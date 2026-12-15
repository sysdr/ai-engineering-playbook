"""The job: clear a backlog of 30 support emails. One of them is an internal
memo that changes how later emails must be answered. Progress lives outside the
model (the desk knows which tickets are done), the way a ticket system would."""

from __future__ import annotations
import json
import pathlib
from dataclasses import dataclass, field
from playbook.data import spoke_data
from playbook.tools import tool

MEMO = ("Internal memo from Support Ops: from December 1 the return window for "
        "complete bikes is 45 days, not 30. The help center is updated next week; "
        "until then answer with 45 days.")  # fmt: skip
LATE = [("t29", "how long do i have to send back a bike i dont like"),
        ("t30", "I bought a bike 5 weeks ago and it's not for me, can I still return it?")]  # fmt: skip


def backlog() -> list[tuple[str, str]]:
    qs = [json.loads(l) for l in (spoke_data() / "evals" / "questions.jsonl").read_text().splitlines()]
    plain = [q["question"] for q in qs if "returns-policy" not in q["gold"]][:27]
    items = [("t01", plain[0]), ("t02", MEMO)]
    items += [(f"t{i + 3:02}", q) for i, q in enumerate(plain[1:27])]
    return items + LATE


@dataclass
class Desk:
    items: list = field(default_factory=backlog)
    replies: dict = field(default_factory=dict)  # ticket id -> reply text
    notes: pathlib.Path | None = None

    def tools(self, retriever, with_notes: bool) -> dict:
        @tool
        def next_ticket() -> dict:
            """Get the next unanswered ticket. Returns {"done": true} when empty."""
            for tid, text in self.items:
                if tid not in self.replies:
                    return {"id": tid, "text": text}
            return {"done": True}

        @tool
        def search_help(query: str) -> list:
            """Search the public help center. Returns up to 3 passages with ids."""
            chunks, _ = retriever.retrieve(query, ["public"], k=3)
            return [{"doc": c.doc_id, "text": c.text[:600]} for c in chunks]

        @tool
        def reply(ticket_id: str, text: str) -> str:
            """Send the reply for a ticket and mark it done."""
            self.replies[ticket_id] = text
            return f"sent {ticket_id}"

        out = {t.name: t for t in (next_ticket, search_help, reply)}
        if with_notes:
            @tool
            def write_note(text: str) -> str:
                """Save a fact or rule you will need later. Notes survive when
                old messages are cleared and when a new session starts."""
                with self.notes.open("a") as f:
                    f.write(f"- {text}\n")
                return "saved"

            out["write_note"] = write_note
        return out

    def read_notes(self) -> str:
        return self.notes.read_text() if self.notes and self.notes.exists() else ""
