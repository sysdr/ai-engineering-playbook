# AI Engineering Playbook

Companion repository for the **AI Engineering Playbook**, a book that takes you from first principles to production AI systems in seven levels (L0 to L6), a product-builder track, a Getting Hired part with system-design interviews, and nine specializations.

Every code listing in the book is pulled from a tested file in this repo, so the printed code and the code that runs never drift apart.

**[Read the sample (PDF)](book/sample/AI-Engineering-Playbook-sample.pdf)**: cover, contents, the full Chapter 19 (RAG) and the design system.

## Find your path

| You are | Start | Target | Study time |
| --- | --- | --- | --- |
| Curious beginner, student, non-technical professional | L0 | L1 | 40–60 h |
| Product manager, designer, founder | L0 | L2 + Product track | 100–140 h |
| Fresher or junior engineer | L0 | L3 | 200–260 h |
| Mid-level software engineer | L1 | L4 | 140–180 h |
| Senior engineer, tech lead, architect | L2 | L6 | 160–220 h |
| Data scientist or ML engineer moving to GenAI | L1 | L5 | 100–140 h |

## Setup

```bash
git clone https://github.com/sysdr/ai-engineering-playbook
cd ai-engineering-playbook
uv sync --all-packages --group dev
cp .env.example .env        # add one model key
uv run pytest chapters/ch19-rag/tests
```

## The running project: Spoke

From Chapter 12 you build **Spoke**, a support assistant for Spoke & Chain, a fictional bike shop. It grows into a production system across the book, with a git tag at the end of each part:

| Tag | After | What Spoke can do |
| --- | --- | --- |
| v0.2 | Part II | Prompted answers, structured output, cost meter, local-model fallback |
| v0.3 | Part III | Grounded answers with citations, streaming web UI, voice FAQ |
| v0.4 | Part IV | Agent with MCP tools and approval gates |
| v1.0 | Part V | Eval gate in CI, tracing, guardrails, red-team tested, deployed |
| v1.1 | Part VI | Its own fine-tuned and distilled ticket router, self-served |

## What companies hire for

[docs/hiring-skills-matrix.md](docs/hiring-skills-matrix.md) maps the skills in 2026 AI engineer job postings to the chapters that teach them. Every chapter ends with an Interview lens section.

## Repository layout

```
packages/playbook/   shared helpers: LLM client, cost meter, eval runner
chapters/chNN-*/     one folder per chapter: src, evals, tests, solutions
spoke/               the running project (api, web, agent, evals, deploy)
capstones/           brief, starter code and rubric for each level
specializations/     starter code for the nine field guides
book/                manuscript, figures, theme and the PDF build
```

## Chapters

Status: Chapters 16 to 51 (Parts III, IV and V) have code, tests and chapter text; the other folders are placeholders in writing order. Part X (specializations) lives in `specializations/`.

### Part I: Foundations (L0)

| Ch | Chapter | Lab | Folder |
| --- | --- | --- | --- |
| 1 | What AI is, and how to use it responsibly | Prompt-comparison diary across three assistants | [`ch01-ai-literacy`](chapters/ch01-ai-literacy) |
| 2 | Python and tooling for AI engineers | uv project with a typed CLI, tests and a GitHub Action | [`ch02-python-tooling`](chapters/ch02-python-tooling) |
| 3 | Software engineering for AI systems | Async FastAPI service with queues, timeouts and tests for non-deterministic output | [`ch03-swe-for-ai`](chapters/ch03-swe-for-ai) |
| 4 | The math you actually need | Vectors, cosine similarity and gradient descent in NumPy | [`ch04-math`](chapters/ch04-math) |
| 5 | Data foundations | Clean, join and split a messy support-ticket dataset | [`ch05-data`](chapters/ch05-data) |
| 6 | Classical machine learning | scikit-learn churn classifier with honest metrics | [`ch06-classical-ml`](chapters/ch06-classical-ml) |
| 7 | Deep learning basics | PyTorch digit classifier (L0 capstone) | [`ch07-deep-learning`](chapters/ch07-deep-learning) |

### Part II: Working with LLMs (L1)

| Ch | Chapter | Lab | Folder |
| --- | --- | --- | --- |
| 8 | How LLMs work | Tokenizer playground and attention in 60 lines of NumPy | [`ch08-how-llms-work`](chapters/ch08-how-llms-work) |
| 9 | Choosing a model | Same task across three models with cost and latency logged | [`ch09-choosing-models`](chapters/ch09-choosing-models) |
| 10 | Prompt engineering with a test set | 30-case prompt test set and a scoring script | [`ch10-prompting`](chapters/ch10-prompting) |
| 11 | Context engineering | Context budgeter that orders and compacts a window | [`ch11-context`](chapters/ch11-context) |
| 12 | Model APIs in real code | Provider-neutral client: streaming, retries, caching, cost | [`ch12-model-apis`](chapters/ch12-model-apis) |
| 13 | Structured outputs and tool calling | Invoice extraction to schema-valid JSON | [`ch13-structured-output`](chapters/ch13-structured-output) |
| 14 | Multimodal basics | Screenshot and PDF question answering | [`ch14-multimodal`](chapters/ch14-multimodal) |
| 15 | Running models locally | Local model behind the same interface (L1 capstone CLI) | [`ch15-local-models`](chapters/ch15-local-models) |

### Part III: Building AI Applications (L2)

| Ch | Chapter | Lab | Folder |
| --- | --- | --- | --- |
| 16 | Embeddings and semantic search | Embed, index and search 5,000 help articles | [`ch16-embeddings`](chapters/ch16-embeddings) |
| 17 | Retrieval stores | Same index in pgvector and Qdrant, benchmarked | [`ch17-vector-stores`](chapters/ch17-vector-stores) |
| 18 | Data pipelines for AI | Incremental ingestion with change detection, dedup and freshness SLAs | [`ch18-data-pipelines`](chapters/ch18-data-pipelines) |
| 19 | RAG from first principles | Measured RAG pipeline with a recall@5 ≥ 0.80 pass bar | [`ch19-rag`](chapters/ch19-rag) |
| 20 | Advanced retrieval | Contextual retrieval, ColPali and a small GraphRAG | [`ch20-advanced-retrieval`](chapters/ch20-advanced-retrieval) |
| 21 | Search quality: query understanding and ranking | Query router, nDCG@10 eval and a fine-tuned reranker | [`ch21-search-quality`](chapters/ch21-search-quality) |
| 22 | Tools in applications and text-to-SQL | Guarded text-to-SQL over the Spoke database | [`ch22-tools-sql`](chapters/ch22-tools-sql) |
| 23 | Conversation state and memory | Session summaries and a forgettable user memory | [`ch23-memory`](chapters/ch23-memory) |
| 24 | Interfaces for AI apps | Streaming Next.js UI with sources and feedback | [`ch24-ui`](chapters/ch24-ui) |
| 25 | Voice and real-time apps | Voice FAQ bot with a latency budget | [`ch25-voice`](chapters/ch25-voice) |
| 26 | Prototyping fast, and when to stop | Prototype in an app builder, then port it (L2 capstone) | [`ch26-prototyping`](chapters/ch26-prototyping) |

### Part IV: Agents and Agentic Systems (L3)

| Ch | Chapter | Lab | Folder |
| --- | --- | --- | --- |
| 27 | Agent fundamentals and workflow patterns | The five workflow patterns in 200 lines each | [`ch27-agent-patterns`](chapters/ch27-agent-patterns) |
| 28 | Designing tools models use well | Refactor 12 overlapping tools into 4 good ones | [`ch28-tool-design`](chapters/ch28-tool-design) |
| 29 | Model Context Protocol | MCP server with OAuth for the Spoke order API | [`ch29-mcp`](chapters/ch29-mcp) |
| 30 | Agent Skills and AGENTS.md | A skill that encodes the refund procedure | [`ch30-skills`](chapters/ch30-skills) |
| 31 | Multi-agent systems and A2A | Subagent research system with an A2A agent card | [`ch31-multi-agent`](chapters/ch31-multi-agent) |
| 32 | Agent frameworks and durable execution | A durable executor, then the same workflow in LangGraph | [`ch32-frameworks`](chapters/ch32-frameworks) |
| 33 | Memory and long-horizon work | Resumable agent with file-based notes | [`ch33-long-horizon`](chapters/ch33-long-horizon) |
| 34 | Evaluating and debugging agents | Trajectory evals, tool-call accuracy and replayable agent traces | [`ch34-agent-evals`](chapters/ch34-agent-evals) |
| 35 | Coding agents and AI-assisted engineering | Fix a failing spec with a coding agent, then gate its diff | [`ch35-coding-agents`](chapters/ch35-coding-agents) |
| 36 | Computer use and browser agents | Browser agent that files a warranty claim | [`ch36-computer-use`](chapters/ch36-computer-use) |
| 37 | Humans in the loop | Approval gates and audit log (L3 capstone) | [`ch37-human-in-loop`](chapters/ch37-human-in-loop) |

### Part V: Production AI Engineering (L4)

| Ch | Chapter | Lab | Folder |
| --- | --- | --- | --- |
| 38 | Error analysis | Label 100 traces and build a failure taxonomy | [`ch38-error-analysis`](chapters/ch38-error-analysis) |
| 39 | Building evals that gate releases | Golden set, assertions and a calibrated LLM judge | [`ch39-evals`](chapters/ch39-evals) |
| 40 | Observability and tracing | OpenTelemetry GenAI traces into Langfuse or Phoenix | [`ch40-observability`](chapters/ch40-observability) |
| 41 | LLMOps and delivery | Eval gate in CI with canary release | [`ch41-llmops`](chapters/ch41-llmops) |
| 42 | Cost and latency engineering | Halve cost with routing and caching at equal quality | [`ch42-cost-latency`](chapters/ch42-cost-latency) |
| 43 | Caching at every layer | Prompt, semantic and result caches with hit-rate and staleness metrics | [`ch43-caching`](chapters/ch43-caching) |
| 44 | Reliability | Fallbacks, timeouts and an incident runbook | [`ch44-reliability`](chapters/ch44-reliability) |
| 45 | Multi-tenant AI products | Per-tenant quotas, rate limits, cost attribution and data isolation | [`ch45-multi-tenant`](chapters/ch45-multi-tenant) |
| 46 | Online experiments for AI features | A/B test two prompts with guardrail metrics and a stopping rule | [`ch46-experiments`](chapters/ch46-experiments) |
| 47 | AI security | Threat-model and red-team the Spoke agent | [`ch47-security`](chapters/ch47-security) |
| 48 | Guardrails | Card redaction, graded injection guard, answers checked against facts | [`ch48-guardrails`](chapters/ch48-guardrails) |
| 49 | Privacy and compliance | Data map, redaction at ingestion, deletion through lineage | [`ch49-privacy`](chapters/ch49-privacy) |
| 50 | Infrastructure for AI services | Health checks, a container, sizing and GPU break-even (L4 capstone) | [`ch50-infra`](chapters/ch50-infra) |
| 51 | Incidents and postmortems | A postmortem from traces and regression cases from public AI failures | [`ch51-incidents`](chapters/ch51-incidents) |

### Part VI: Models in Depth (L5)

| Ch | Chapter | Lab | Folder |
| --- | --- | --- | --- |
| 52 | Transformer internals: build a GPT | nanoGPT-style model trained on a small corpus | [`ch52-gpt-from-scratch`](chapters/ch52-gpt-from-scratch) |
| 53 | Fine-tuning: SFT, LoRA, QLoRA | LoRA fine-tune vs prompted baseline on your eval | [`ch53-fine-tuning`](chapters/ch53-fine-tuning) |
| 54 | Fine-tuning embeddings and rerankers | Domain-tuned embedding model beats the base model on your recall@10 | [`ch54-embedding-tuning`](chapters/ch54-embedding-tuning) |
| 55 | Preference tuning and RL | DPO, then GRPO with a code verifier | [`ch55-preference-rl`](chapters/ch55-preference-rl) |
| 56 | Data for models | Synthetic data with dedup and decontamination | [`ch56-model-data`](chapters/ch56-model-data) |
| 57 | Distillation and small models | Distil the ticket router into a 1B model | [`ch57-distillation`](chapters/ch57-distillation) |
| 58 | Inference and serving | vLLM load test with throughput and cost report | [`ch58-serving`](chapters/ch58-serving) |
| 59 | Experiment tracking and MLOps | Tracked runs, model registry and drift monitor for the ticket router | [`ch59-mlops`](chapters/ch59-mlops) |
| 60 | Hardware and compute | GPU sizing calculator | [`ch60-hardware`](chapters/ch60-hardware) |
| 61 | Multimodal and generative media | Fine-tune a small vision-language model | [`ch61-multimodal-models`](chapters/ch61-multimodal-models) |
| 62 | On-device and edge AI | Run Spoke's classifier in the browser with WebGPU | [`ch62-edge`](chapters/ch62-edge) |
| 63 | Interpretability basics | Probe and steer a small model (L5 capstone) | [`ch63-interpretability`](chapters/ch63-interpretability) |

### Part VII: Architecture and Leadership (L6)

| Ch | Chapter | Lab | Folder |
| --- | --- | --- | --- |
| 64 | Reference architectures for AI systems | Architecture review of Spoke at 1M users | [`ch64-architecture`](chapters/ch64-architecture) |
| 65 | Platforms and enablement | Golden-path template for a new AI feature | [`ch65-platform`](chapters/ch65-platform) |
| 66 | Agent identity, permissions and trust | Delegated OAuth with scoped, short-lived tokens | [`ch66-agent-identity`](chapters/ch66-agent-identity) |
| 67 | Regulation and governance | AI risk register and EU AI Act classification | [`ch67-governance`](chapters/ch67-governance) |
| 68 | Safety and alignment literacy | Read and summarise a frontier safety framework | [`ch68-safety`](chapters/ch68-safety) |
| 69 | From research to roadmap | One-page research brief turned into a bet | [`ch69-research`](chapters/ch69-research) |
| 70 | Strategy and economics | Unit-economics model for an AI feature | [`ch70-economics`](chapters/ch70-economics) |
| 71 | Leading the practice | Company AI platform proposal (L6 capstone) | [`ch71-leadership`](chapters/ch71-leadership) |

### Part VIII: The Product Builder Track (P)

| Ch | Chapter | Lab | Folder |
| --- | --- | --- | --- |
| 72 | Finding the right problem | One-afternoon feasibility check on 20 real examples | [`ch72-problem`](chapters/ch72-problem) |
| 73 | Specs as evals, and prototypes in a day | Spec written as an eval suite | [`ch73-specs-evals`](chapters/ch73-specs-evals) |
| 74 | UX for AI and agents | Approval, undo and progress patterns in the UI | [`ch74-ux`](chapters/ch74-ux) |
| 75 | Pricing, feedback loops and trust | Cost-per-task and margin model | [`ch75-pricing`](chapters/ch75-pricing) |
| 76 | Launch, measure and defend | Launch checklist and metrics dashboard (Product capstone) | [`ch76-launch`](chapters/ch76-launch) |

### Part IX: Getting Hired (Career)

| Ch | Chapter | Lab | Folder |
| --- | --- | --- | --- |
| 77 | What companies test, and how to show it | Map your work to a real job posting and close the gaps | [`ch77-hiring-map`](chapters/ch77-hiring-map) |
| 78 | AI system design interviews: eight worked designs | Design, size and defend a support agent for 1M users | [`ch78-system-design`](chapters/ch78-system-design) |
| 79 | Coding rounds and take-homes | Build a RAG service with evals in 60 minutes | [`ch79-coding-rounds`](chapters/ch79-coding-rounds) |
| 80 | A portfolio that proves skill | Publish three capstones with eval reports and demo videos | [`ch80-portfolio`](chapters/ch80-portfolio) |

## Licence

Code: MIT (see `LICENSE`). Book text and figures: CC BY-NC 4.0 (proposed).
