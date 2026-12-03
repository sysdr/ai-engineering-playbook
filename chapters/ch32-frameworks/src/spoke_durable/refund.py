"""The refund workflow from Chapter 30, made durable. Three side effects with
very different costs of running twice: a lookup (free), a payment (very bad) and
an email (embarrassing)."""

from __future__ import annotations
from dataclasses import dataclass, field
from .journal import Crash, Run


@dataclass
class Outside:
    """The outside world, so tests can count what really happened."""
    payments: dict = field(default_factory=dict)  # idempotency key -> amount
    charges: list = field(default_factory=list)  # every payout actually sent
    emails: list = field(default_factory=list)
    attempts: int = 0  # how many times our code called pay()

    def pay(self, amount: float, key: str | None = None) -> str:
        self.attempts += 1
        if key and key in self.payments:  # the provider dedupes on the key
            return f"pay-{list(self.payments).index(key)}"
        self.charges.append(amount)
        if key:
            self.payments[key] = amount
        return f"pay-{len(self.charges) - 1}"

    def email(self, to: int, text: str) -> None:
        self.emails.append((to, text))


def _maybe_crash(value, crash: bool):
    """Paid, but died before the journal write: the worst moment to crash."""
    if crash:
        raise Crash("killed between the payment and the journal write")
    return value


ORDER = {"order_id": 140, "customer": 95, "total": 18.0, "status": "delivered"}


def naive(world: Outside, crash_after: str | None = None) -> str:
    """No journal: on retry the whole function runs again."""
    order = dict(ORDER)
    pid = world.pay(order["total"])
    if crash_after == "pay":
        raise Crash("pod evicted")
    world.email(order["customer"], f"Refund {pid} for ${order['total']:.2f} is on its way.")
    return pid


# --8<-- [start:workflow]
def durable(run: Run, world: Outside, crash_after: str | None = None) -> str:
    order = run.step("lookup", lambda: dict(ORDER))
    key = run.key()  # (1) same key on every attempt of this step
    pid = run.step("pay", lambda: _maybe_crash(
        world.pay(order["total"], key=key), crash_after == "pay:inside"))  # fmt: skip
    if crash_after == "pay":
        raise Crash("pod evicted")
    run.step("email", lambda: world.email(
        order["customer"], f"Refund {pid} for ${order['total']:.2f} is on its way."))  # fmt: skip
    return pid


# --8<-- [end:workflow]
