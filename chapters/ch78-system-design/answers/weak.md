# Design a support agent for 1M users

## Requirements
It should answer customer questions well and be fast.

## Architecture
Use a big model with a vector database. Put the help articles in it and send the
best chunks to the model with the question. Use an agent framework so it can call tools.

## Evals
We would test it with some questions before launch.

## Cost
Use a good model, it should not cost too much.
