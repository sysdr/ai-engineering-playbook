# Hiring skills matrix

What AI engineer job postings ask for in 2026, and where the book teaches it.

**Share of postings** comes from LogicStack's analysis of 390 AI engineer postings at 69 companies (July 2026): [AI Engineer Roadmap 2026](https://logicstack.org/blog/ai-engineer-roadmap-2026). Rows without a share are recurring hiring signals described by hiring managers ([LLMHire, 2026](https://llmhire.com/blog/top-10-ai-engineering-skills-hiring-managers-2026)); they are not measured shares.

| Skill employers ask for | Share of postings | What interviewers look for | Chapters |
| --- | --- | --- | --- |
| LLM fundamentals | 63% | Tokens, attention, sampling, model choice with evidence | 8, 9, 11 |
| Python, production quality | 59% | Typed, tested, async services; not notebook-only work | 2, 3, 12 |
| Evals | 56% | Error analysis, golden sets, calibrated LLM judges, knowing when evals mislead | 10, 19, 34, 38, 39 |
| Agents | 50% | When a workflow beats an agent, tool design, recovery from errors, agent evals | 27–37 |
| PyTorch | 33% | Training a model yourself, not only API calls | 7, 52 |
| RAG | 26% | Diagnosing retrieval failures, chunking, hybrid search, reranking | 16–21 |
| Fine-tuning | 26% | A fine-tuned open model that beats a prompted baseline, with configs in a public repo | 53, 54, 55 |
| Inference and serving | — | KV cache, continuous batching, PagedAttention, p99 and cost-per-token gains | 58, 60 |
| MLOps | — | Experiment tracking, registries, drift and quality monitoring | 41, 59 |
| Multimodal | — | Document, voice or vision work | 14, 25, 61 |
| Safety and security | — | Red teaming, guardrails, NIST AI RMF awareness | 47, 48, 67, 68 |
| System design | — | End-to-end designs with cost, latency, permissions and failure modes | 19, 64, 78 |

Signals hiring managers call overrated: notebook-only demos, basic chat API wrappers, and framework familiarity without evals.
