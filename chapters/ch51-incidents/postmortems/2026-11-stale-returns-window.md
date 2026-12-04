# Postmortem: Spoke quoted last year's 30-day returns window

Status: reviewed. Blameless.

## Summary
For one week Spoke told customers that bikes can be returned within 30 days. The policy has been 45 days
since the returns memo. 73 of 1,000 conversations got the old number, across all three shops. Fixed in
prompt v5 with the memo in context and a release-gate case that checks the number.

## Impact (from traces, not memory)
`spoke-incidents impact`: 73 conversations (7.3% of traffic), 65 customers, three shops, days 0 to 6.
44 of them were asking for a refund, so some customers may have given up on a return they were owed.
Thumbs-down feedback: 0 of 73.

## Detection
Error analysis (Ch. 38), reading 100 traces, six days after the memo. No alarm fired: not one of the 73
customers clicked thumbs-down, and nothing compared answers with the current policy.

## Timeline (local time)
| Time | Event |
|---|---|
| Day 0, 09:00 | Returns memo published on the help center; old page left in the index |
| Day 0, 09:40 | First answer quoting 30 days |
| Day 6, 15:10 | Reviewer codes "stale_policy" in error analysis |
| Day 6, 17:30 | v5 prompt with the memo ships through the gate (Ch. 39) |
| Day 7, 10:00 | Support contacts affected refund customers and honors 45 days |

## Contributing factors
1. The old returns page stayed in the search index next to the new memo; retrieval returned it.
2. The prompt had no rule for which of two conflicting policy pages wins.
3. No output check compared policy numbers with the current policy (added in Ch. 48).
4. Thumbs-down was the only live signal, and it covers about 3% of failures (Ch. 38).

## What went well
Traces had the retrieved document ids, so every affected conversation was found in minutes.

## Action items
| Action | Type | Owner | Due | Regression case |
|---|---|---|---|---|
| Retire superseded pages from the index on publish | prevent | content | Day 14 | g01 to g06 |
| Output guard: policy numbers must match the current memo | detect | Spoke team | Day 10 | Ch. 48 `output` |
| Alert when guard firings rise above 1% of answers | detect | on-call | Day 14 | - |
| Email affected refund customers, honor 45 days | mitigate | support | Day 7 | - |
