"""Five workflow patterns. Code decides the path; the model fills in the steps."""

from __future__ import annotations
import json
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from playbook import llm


def ask(system: str, user: str, model: str = "fast", **kw) -> str:
    return llm.complete(model, system, user, max_tokens=kw.get("max_tokens", 400)).text


def parse_json(text: str, default):
    try:
        return json.loads(text)
    except (json.JSONDecodeError, TypeError):
        return default


# --8<-- [start:chain]
def chain(ticket: str) -> dict:
    """1. Prompt chaining: fixed steps, with a check in code between them."""
    facts = ask("Extract the order number, product and problem as JSON.", ticket)
    data = parse_json(facts, {})
    if not data.get("problem"):  # gate: stop early instead of guessing
        return {"status": "needs_info", "reply": "Could you tell me what went wrong?"}
    draft = ask("Write a short, kind reply to this bike-shop ticket.", facts)
    return {"status": "drafted", "reply": ask("Fix tone: warm, plain, brief.", draft)}


# --8<-- [end:chain]

ROUTES = ("order", "policy", "repair", "other")


# --8<-- [start:route]
def route(message: str) -> str:
    """2. Routing: one cheap call picks the lane; each lane has its own prompt."""
    label = ask(
        f"Classify the customer message. Reply with one word: {', '.join(ROUTES)}.",
        message,
        max_tokens=5,
    ).strip().lower()
    return label if label in ROUTES else "other"  # unknown label: safe default


# --8<-- [end:route]


# --8<-- [start:parallel]
def parallel_check(answer: str, question: str, votes: int = 3) -> dict:
    """3. Parallelization: independent checks at once, and a majority vote."""
    checks = {
        "on_topic": "Does the answer address the question? Reply yes or no.",
        "no_promise": "Does the answer avoid promising refunds or dates? yes/no.",
    }
    prompt = f"Question: {question}\nAnswer: {answer}"
    with ThreadPoolExecutor() as pool:  # sectioning: different checks
        res = dict(zip(checks, pool.map(lambda s: ask(s, prompt), checks.values())))
        ballots = list(pool.map(  # voting: same check, several samples
            lambda _: ask(checks["no_promise"], prompt), range(votes)))  # fmt: skip
    majority = Counter(b.strip().lower()[:3] for b in ballots).most_common(1)[0][0]
    ok = all(v.strip().lower().startswith("yes") for v in res.values())
    return {"checks": res, "vote": majority, "pass": ok and majority == "yes"}


# --8<-- [end:parallel]


# --8<-- [start:orchestrator]
def orchestrate(request: str, max_workers: int = 4) -> dict:
    """4. Orchestrator-workers: the model plans the subtasks at run time."""
    plan = parse_json(
        ask("Split this request into at most 4 independent subtasks."
            " Reply with a JSON list of strings.", request),  # fmt: skip
        [request],
    )[:max_workers]
    with ThreadPoolExecutor() as pool:
        parts = list(pool.map(lambda t: ask("Do this one subtask well.", t), plan))
    merged = "\n\n".join(f"## {t}\n{p}" for t, p in zip(plan, parts))
    return {"plan": plan, "answer": ask("Combine into one clear answer.", merged)}


# --8<-- [end:orchestrator]


# --8<-- [start:evaluator]
def evaluate_optimize(task: str, criteria: str, rounds: int = 3) -> dict:
    """5. Evaluator-optimizer: write, grade against criteria, revise."""
    draft, history = ask("Write the requested text.", task), []
    for i in range(rounds):
        verdict = parse_json(
            ask(f"Grade against: {criteria}. Reply JSON"
                ' {"pass": true|false, "feedback": "..."}', draft),  # fmt: skip
            {"pass": False, "feedback": "unreadable grade"},
        )
        history.append(verdict)
        if verdict.get("pass"):
            return {"text": draft, "rounds": i + 1, "history": history}
        draft = ask("Revise using the feedback.", f"{draft}\n\n{verdict['feedback']}")
    return {"text": draft, "rounds": rounds, "history": history, "pass": False}


# --8<-- [end:evaluator]
