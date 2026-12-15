"""spoke-local report: the Part II capstone. Every check reruns a chapter's real code offline."""

from __future__ import annotations

from playbook import llm


def checks():
    from spoke_llm import tokens
    tok = tokens.shop_tokenizer()
    text = "My chain keeps falling off"
    yield "8", "tokenizer round-trips shop text", tok.decode(tok.encode(text)) == text, \
        f"{len(tok.encode(text))} tokens"

    from spoke_choose.compare import compare
    _, picks = compare()
    yield "9", "a model clears the bar for every task", all(picks.values()), \
        ", ".join(f"{k}: {v}" for k, v in picks.items())

    from spoke_prompt.score import score
    f = score("v5")
    yield "10", "prompt v5 passes the 30-case test set", not any(f.values()), \
        f"{sum(not x for x in f.values())}/30"

    from spoke_context.budget import audit
    from spoke_context.material import chats
    r = audit(chats(), 1200)["budgeter"]
    yield "11", "context fits and keeps the order number", r["fits"] == 1 and r["order"] == 1, \
        f"policy fact kept {r['policy']:.0%}"

    from spoke_client.demo import run
    r = run("+breaker", outage=True)
    yield "12", "client survives an outage of the main model", r["ok"] == 1.0, \
        f"{r['provider_calls']} provider calls"

    from spoke_extract import extract, refund
    e = extract.score("strict + checks")
    ok, n = refund.score()
    yield "13", "no wrong invoice accepted; refund tool exact", e["wrong_but_accepted"] == 0 and ok == n, \
        f"{round(e['accepted'] * 40)}/40 accepted, refunds {ok}/{n}"

    from spoke_see.ask import sweep
    from spoke_see.docs import route, samples
    full = sweep(edges=(1568,))[0]
    routed = all(route(p)["path"] == ("text" if n.startswith("digital") else "image") for n, p in samples())
    yield "14", "screenshots read at full size; PDFs routed", full["right"] == 20 and routed, \
        f"{full['right']}/20 right"

    from spoke_prompt import sim
    from spoke_prompt.score import score as score_prompt
    from .backend import LocalBackend
    from .stub import serve
    url, server = serve(sim.model().respond)
    try:
        with llm.use(LocalBackend(url)):
            local = score_prompt("v5", live=True)                  # live: whatever backend is in use
    finally:
        server.shutdown()
    yield "15", "the same test set passes through the local backend", not any(local.values()), \
        f"{sum(not x for x in local.values())}/30 over HTTP"


def report() -> bool:
    print("Part II capstone: a model layer you control")
    ok_all = True
    for ch, name, ok, detail in checks():
        ok_all &= bool(ok)
        print(f"  {'PASS' if ok else 'FAIL'}  ch{ch:>2s}  {name:50s} {detail}")
    print(f"{'all checks pass' if ok_all else 'some checks fail'}")
    return ok_all
