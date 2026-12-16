# Take-home: answer customer questions from the help center

Time spent: 60 minutes, plus 10 for this write-up.

## How to run
```
uv run spoke-takehome ask "my chain keeps falling off"
uv run spoke-takehome eval
uv run pytest chapters/ch79-coding-rounds
```

## Results
On the 60 questions in `data/spoke/evals/questions.jsonl`, threshold 5.0:
- hit@3 82% on the 50 in-scope questions (5 are product lookups that need the database, so the ceiling is 90%)
- cited the right article 70% of the time
- wrongly abstained on 8% of in-scope questions
- abstained on 80% of the 10 out-of-scope questions

## Decisions
- BM25 in plain Python instead of embeddings: 40 articles, no service to run, and it is easy to debug in an hour.
- Simple suffix stemming: it raised hit@3 from 78% to 82% and right citations from 62% to 70%.
- Staff-only articles are not indexed at all, so they can never reach a customer.
- Abstain below a score of 5.0, chosen from the threshold sweep: below it out-of-scope answers rise fast, above it good answers are lost.
- Every citation must be one of the retrieved articles, or the service abstains.

## Limitations
- Words that mean the same thing but share no letters ("send back" and "return") are missed. Embeddings or query rewriting would fix it.
- Product lookups need the shop database, which this service does not use.
- The offline model quotes one sentence; a real model would be tested on the same eval before release.

## Next
1. Add embeddings and hybrid search, and rerun the same eval.
2. Route product questions to a lookup tool.
3. Add the 8% wrongly abstained questions to a regression set.
