"""A day at the approvals desk, with a clock we control."""

from __future__ import annotations
from playbook import llm
from spoke_agents.loop import run_agent
from spoke_agents.shop import Session, make_tools
from spoke_agents.standin import agent_standin
from .gate import Approvals

REQUESTS = [(95, 140), (394, 245), (86, 193), (53, 385)]  # (customer, order)


def card_text(c: dict) -> str:
    who = {"approve": "a lead or manager", "manager": "a manager"}[c["tier"]]
    return (f"#{c['request']} Refund ${c['amount_usd']:,.2f} on order {c['args']['order_id']} "
            f"for customer {c['customer']}. Reason given: \"{c['args']['reason']}\". Needs {who}.")


def day(verbose: bool = True):
    now = [9 * 3600.0]  # 09:00
    desk = Approvals(clock=lambda: now[0])
    say = print if verbose else (lambda *a: None)
    with llm.use(llm.FakeLLM(agent_standin)):  # the Chapter 27 agent: no skill, refunds directly
        for customer, order in REQUESTS:
            tools = desk.gate(make_tools(Session(customer)), customer)
            run = run_agent(f"Please refund order {order}", tools)
            say(f"{now[0] / 3600:05.2f}h customer {customer:>3}, order {order}: {run.steps[-1].result[:64]}")
            now[0] += 300
    say("\nqueue:")
    for c in desk.queue("pending"):
        say("  " + card_text(c))
    now[0] += 1800
    desk.open_card(1)
    now[0] += 95  # dana reads the card and the order
    say("\n#1 dana:  " + desk.decide(1, "dana", "lead", approve=True, note="checked photos"))
    say("#2 dana:  " + desk.decide(2, "dana", "lead", approve=True))
    desk.open_card(2)
    now[0] += 2  # lee clicks Approve two seconds after opening a $3,514 card
    say("#2 lee:   " + desk.decide(2, "lee", "manager", approve=True))
    say("#1 lee:   " + desk.decide(1, "lee", "manager", approve=True))
    now[0] += 5 * 3600
    say(f"#{', #'.join(map(str, desk.expire()))} expired at {now[0] / 3600:05.2f}h; nothing ran, customer told")
    say(f"approvals faster than a person can read: {desk.rubber_stamps()}")
    return desk
