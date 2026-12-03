"""Short-term memory: the turns that fit, plus a summary of the ones that did not."""
from __future__ import annotations
from dataclasses import dataclass, field
from playbook import llm


def n_tokens(text: str) -> int:
    return max(1, round(len(text) / 4))          # rough rule: 4 characters per token in English


SUMMARIZE = """Update the running summary of a support conversation with the new turns.
Keep: what the customer wants, order numbers, products, decisions, open questions.
Drop: greetings and small talk. At most 120 words."""


# --8<-- [start:window]
@dataclass
class Conversation:
    budget: int = 1500                            # tokens for history in each request
    summary: str = ""
    turns: list[dict] = field(default_factory=list)
    summarized_upto: int = 0

    def add(self, role: str, text: str) -> None:
        self.turns.append({"role": role, "content": text})
        if sum(n_tokens(t["content"]) for t in self.turns[self.summarized_upto:]) > self.budget:
            self._roll()

    def _roll(self) -> None:
        live = self.turns[self.summarized_upto:]
        cut = len(live) // 2                      # (1) fold the older half into the summary
        old = "\n".join(f"{t['role']}: {t['content']}" for t in live[:cut])
        self.summary = llm.complete("fast", SUMMARIZE, f"Summary so far:\n{self.summary}\n\nNew turns:\n{old}",
                                    max_tokens=200).text
        self.summarized_upto += cut

    def window(self) -> list[dict]:
        head = [{"role": "user", "content": f"(Earlier in this chat: {self.summary})"}] if self.summary else []
        return head + self.turns[self.summarized_upto:]   # (2) summary first, recent turns verbatim
# --8<-- [end:window]
