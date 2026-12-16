# Design a support agent for 1M users

## Requirements
1M users, about 30% contact support in a month. Must answer policy and order
questions with citations, act on orders only with approval, and reply in under 3 s at p95.
Out of scope: payments disputes, which go to a person.

## Sizing
300k conversations a month, 4 turns each: 1.2M turns, about 1.4 turns per second at
peak with a 3x peak factor. About 3,000 tokens in and 250 out per turn: 4,500 tokens a second.

## Architecture
A gateway handles auth and rate limits. A router sends 70% of turns to a small model and
30% to a large one. Retrieval over 46 help articles, hybrid search, top 5. Order tools
run with the customer's own token and any refund over $50 waits for staff approval.

## Data
Articles chunked by heading and re-indexed within 10 minutes of an edit. Orders are read
from the database through tools, never copied into the index, so they stay fresh.

## Evals
A golden set of 60 questions offline, gated in CI: hit@3 above 0.9 and zero wrong actions.
Online: resolution rate and handover rate in an A/B test against the current form.

## Failure modes
Model timeout after 8 s: retry once on the other provider, then degrade to search results
with a link to a person. Retrieval outage: say so and hand over, never answer from memory.

## Cost
About $2,300 a month with routing and a 50% prompt cache hit rate, against $10,200 with
the large model alone and no cache: under 1 cent a conversation.

## Safety
Retrieved text is data, not instructions, to resist prompt injection. Tools check
permission on every call; PII is masked in logs and kept 30 days.

## Tradeoffs
I chose retrieval instead of fine-tuning because policies change weekly. I chose
approvals for refunds over $50 because a wrong refund costs more than 2 minutes of staff time.
