"""`spoke-obs latency|trace|sample|span`: the Chapter 40 lab, offline.
`--otlp URL` also sends every span to a collector, Langfuse or Phoenix."""

from __future__ import annotations
import argparse
import json
from opentelemetry.trace import StatusCode
from .analysis import by_trace, head_sample, latency_table, ms, pct, tail_sample, tree
from .demo import day


def main(argv=None):
    ap = argparse.ArgumentParser(prog="spoke-obs")
    ap.add_argument("cmd", choices=["latency", "trace", "sample", "span"])
    ap.add_argument("--otlp", help="e.g. http://localhost:6006/v1/traces for Phoenix")
    ap.add_argument("--capture", action="store_true", help="record prompts and replies (redacted)")
    a = ap.parse_args(argv)
    exporter = None
    if a.otlp:
        from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
        exporter = OTLPSpanExporter(endpoint=a.otlp)
    spans = day(capture=a.capture, exporter=exporter)
    traces = by_trace(spans)
    roots = [s for s in spans if s.parent is None]
    if a.cmd == "latency":
        d = [ms(r) for r in roots]
        print(f"{len(traces)} conversations, {len(spans)} spans; "
              f"end to end p50 {pct(d, .5):,.0f} ms, p95 {pct(d, .95):,.0f} ms")
        print(f"{'span':34} {'count':>5} {'p50 ms':>7} {'p95 ms':>7} {'errors':>6}")
        for name, n, p50, p95, err in latency_table(spans):
            print(f"{name:34} {n:>5} {p50:>7,.0f} {p95:>7,.0f} {err:>6}")
    elif a.cmd == "trace":
        slow = max(roots, key=ms)
        print(f"slowest conversation: {slow.attributes['gen_ai.conversation.id']} "
              f"({slow.attributes['spoke.intent']}, {slow.attributes['spoke.tenant']})")
        print(tree(traces[slow.context.trace_id]))
        failed = next(tid for tid, ss in traces.items()
                      if any(s.status.status_code == StatusCode.ERROR and "payments" in (s.status.description or "")
                             for s in ss))  # fmt: skip
        print("\na failed refund:")
        print(tree(traces[failed]))
    elif a.cmd == "sample":
        slow_ms = pct([ms(r) for r in roots], 0.95)
        errs = {tid for tid, ss in traces.items() if any(s.status.status_code == StatusCode.ERROR for s in ss)}
        for name, kept in [("head 10%", head_sample(traces)), ("tail: errors + slow + 10%", tail_sample(traces, slow_ms))]:
            print(f"{name:26} keeps {len(kept):>3} of {len(traces)} traces "
                  f"({len(kept) / len(traces):.0%}); errors kept {len(kept & errs)}/{len(errs)}")
    else:
        chat = next(s for s in spans if s.name.startswith("chat"))
        print(json.dumps({"name": chat.name, "kind": str(chat.kind), "attributes": dict(chat.attributes)},
                         indent=1, default=list))
