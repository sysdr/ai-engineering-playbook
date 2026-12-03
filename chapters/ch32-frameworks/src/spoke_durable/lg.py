"""The same refund workflow in LangGraph's functional API. The checkpointer is
the journal, @task is run.step, and interrupt() pauses for a person."""

from __future__ import annotations
from langgraph.func import entrypoint, task
from langgraph.types import interrupt
from .journal import Crash
from .refund import ORDER, Outside


# --8<-- [start:langgraph]
def build(world: Outside, checkpointer, crashes: list[str], order: dict = ORDER):
    @task
    def lookup() -> dict:
        return dict(order)

    @task
    def pay(total: float, key: str) -> str:
        return world.pay(total, key=key)

    @task
    def email(customer: int, text: str) -> None:
        world.email(customer, text)

    @entrypoint(checkpointer=checkpointer)  # (1) every task result is saved
    def refund(order_id: int) -> str:
        order = lookup().result()
        if order["total"] > 500 and not interrupt({"approve": order}):  # (2)
            return "declined"
        pid = pay(order["total"], key=f"refund-{order_id}").result()
        if crashes and crashes.pop(0) == "pay":
            raise Crash("pod evicted")
        note = f"Refund {pid} for ${order['total']:.2f} is on its way."
        email(order["customer"], note).result()
        return pid

    return refund


# --8<-- [end:langgraph]
