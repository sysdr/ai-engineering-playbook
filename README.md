# AI Engineering Playbook

Companion repository for the **AI Engineering Playbook**, a book that takes you from first principles to production AI systems in seven levels (L0 to L6), a product-builder track and nine specializations.

Every code listing in the book is pulled from a tested file in this repo, so the printed code and the code that runs never drift apart.

**[Read the sample (PDF)](book/sample/AI-Engineering-Playbook-sample.pdf)**: cover, contents, the full Chapter 17 and the design system.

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
uv run pytest chapters/ch17-rag/tests
```

## The running project: Spoke

From Chapter 11 you build **Spoke**, a support assistant for Spoke & Chain, a fictional bike shop. It grows into a production system across the book, with a git tag at the end of each part:

| Tag | After | What Spoke can do |
| --- | --- | --- |
| v0.2 | Part II | Prompted answers, structured output, cost meter, local-model fallback |
| v0.3 | Part III | Grounded answers with citations, streaming web UI, voice FAQ |
| v0.4 | Part IV | Agent with MCP tools and approval gates |
| v1.0 | Part V | Eval gate in CI, tracing, guardrails, red-team tested, deployed |
| v1.1 | Part VI | Its own fine-tuned and distilled ticket router, self-served |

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

Status: Chapter 17 has its core code; the other folders are placeholders in the order they will be written.

### Part I: Foundations (L0)

| Ch | Chapter | Lab | Folder |
| --- | --- | --- | --- |
| 1 | What AI is, and how to use it responsibly | Prompt-comparison diary across three assistants | [`ch01-ai-literacy`](chapters/ch01-ai-literacy) |
| 2 | Python and tooling for AI engineers | uv project with a typed CLI, tests and a GitHub Action | [`ch02-python-tooling`](chapters/ch02-python-tooling) |
| 3 | The math you actually need | Vectors, cosine similarity and gradient descent in NumPy | [`ch03-math`](chapters/ch03-math) |
| 4 | Data foundations | Clean, join and split a messy support-ticket dataset | [`ch04-data`](chapters/ch04-data) |
| 5 | Classical machine learning | scikit-learn churn classifier with honest metrics | [`ch05-classical-ml`](chapters/ch05-classical-ml) |
| 6 | Deep learning basics | PyTorch digit classifier (L0 capstone) | [`ch06-deep-learning`](chapters/ch06-deep-learning) |

### Part II: Working with LLMs (L1)

| Ch | Chapter | Lab | Folder |
| --- | --- | --- | --- |
| 7 | How LLMs work | Tokenizer playground and attention in 60 lines of NumPy | [`ch07-how-llms-work`](chapters/ch07-how-llms-work) |
| 8 | Choosing a model | Same task across three models with cost and latency logged | [`ch08-choosing-models`](chapters/ch08-choosing-models) |
| 9 | Prompt engineering with a test set | 30-case prompt test set and a scoring script | [`ch09-prompting`](chapters/ch09-prompting) |
| 10 | Context engineering | Context budgeter that orders and compacts a window | [`ch10-context`](chapters/ch10-context) |
| 11 | Model APIs in real code | Provider-neutral client: streaming, retries, caching, cost | [`ch11-model-apis`](chapters/ch11-model-apis) |
| 12 | Structured outputs and tool calling | Invoice extraction to schema-valid JSON | [`ch12-structured-output`](chapters/ch12-structured-output) |
| 13 | Multimodal basics | Screenshot and PDF question answering | [`ch13-multimodal`](chapters/ch13-multimodal) |
| 14 | Running models locally | Local model behind the same interface (L1 capstone CLI) | [`ch14-local-models`](chapters/ch14-local-models) |

### Part III: Building AI Applications (L2)

| Ch | Chapter | Lab | Folder |
| --- | --- | --- | --- |
| 15 | Embeddings and semantic search | Embed, index and search 5,000 help articles | [`ch15-embeddings`](chapters/ch15-embeddings) |
| 16 | Retrieval stores | Same index in pgvector and Qdrant, benchmarked | [`ch16-vector-stores`](chapters/ch16-vector-stores) |
| 17 | RAG from first principles | Measured RAG pipeline with a recall@5 ≥ 0.80 pass bar | [`ch17-rag`](chapters/ch17-rag) |
| 18 | Advanced retrieval | Contextual retrieval, ColPali and a small GraphRAG | [`ch18-advanced-retrieval`](chapters/ch18-advanced-retrieval) |
| 19 | Tools in applications and text-to-SQL | Guarded text-to-SQL over the Spoke database | [`ch19-tools-sql`](chapters/ch19-tools-sql) |
| 20 | Conversation state and memory | Session summaries and a forgettable user memory | [`ch20-memory`](chapters/ch20-memory) |
| 21 | Interfaces for AI apps | Streaming Next.js UI with sources and feedback | [`ch21-ui`](chapters/ch21-ui) |
| 22 | Voice and real-time apps | Voice FAQ bot with a latency budget | [`ch22-voice`](chapters/ch22-voice) |
| 23 | Prototyping fast, and when to stop | Prototype in an app builder, then port it (L2 capstone) | [`ch23-prototyping`](chapters/ch23-prototyping) |

### Part IV: Agents and Agentic Systems (L3)

| Ch | Chapter | Lab | Folder |
| --- | --- | --- | --- |
| 24 | Agent fundamentals and workflow patterns | The five workflow patterns in 200 lines each | [`ch24-agent-patterns`](chapters/ch24-agent-patterns) |
| 25 | Designing tools models use well | Refactor 12 overlapping tools into 4 good ones | [`ch25-tool-design`](chapters/ch25-tool-design) |
| 26 | Model Context Protocol | MCP server with OAuth for the Spoke order API | [`ch26-mcp`](chapters/ch26-mcp) |
| 27 | Agent Skills and AGENTS.md | A skill that encodes the refund procedure | [`ch27-skills`](chapters/ch27-skills) |
| 28 | Multi-agent systems and A2A | Subagent research system with an A2A agent card | [`ch28-multi-agent`](chapters/ch28-multi-agent) |
| 29 | Agent frameworks and durable execution | One agent in three SDKs, then made durable | [`ch29-frameworks`](chapters/ch29-frameworks) |
| 30 | Memory and long-horizon work | Resumable agent with file-based notes | [`ch30-long-horizon`](chapters/ch30-long-horizon) |
| 31 | Coding agents and AI-assisted engineering | Ship a feature end to end with a coding agent | [`ch31-coding-agents`](chapters/ch31-coding-agents) |
| 32 | Computer use and browser agents | Browser agent that files a warranty claim | [`ch32-computer-use`](chapters/ch32-computer-use) |
| 33 | Humans in the loop | Approval gates and audit log (L3 capstone) | [`ch33-human-in-loop`](chapters/ch33-human-in-loop) |

### Part V: Production AI Engineering (L4)

| Ch | Chapter | Lab | Folder |
| --- | --- | --- | --- |
| 34 | Error analysis | Label 100 traces and build a failure taxonomy | [`ch34-error-analysis`](chapters/ch34-error-analysis) |
| 35 | Building evals that gate releases | Golden set, assertions and a calibrated LLM judge | [`ch35-evals`](chapters/ch35-evals) |
| 36 | Observability and tracing | OpenTelemetry GenAI traces into Langfuse or Phoenix | [`ch36-observability`](chapters/ch36-observability) |
| 37 | LLMOps and delivery | Eval gate in CI with canary release | [`ch37-llmops`](chapters/ch37-llmops) |
| 38 | Cost and latency engineering | Halve cost with routing and caching at equal quality | [`ch38-cost-latency`](chapters/ch38-cost-latency) |
| 39 | Reliability | Fallbacks, timeouts and an incident runbook | [`ch39-reliability`](chapters/ch39-reliability) |
| 40 | AI security | Threat-model and red-team the Spoke agent | [`ch40-security`](chapters/ch40-security) |
| 41 | Guardrails and safety | Input/output guards and PII redaction | [`ch41-guardrails`](chapters/ch41-guardrails) |
| 42 | Privacy and data governance | Retention and deletion pipeline for traces | [`ch42-privacy`](chapters/ch42-privacy) |
| 43 | Infrastructure | Deploy Spoke with Docker, then serverless GPU (L4 capstone) | [`ch43-infra`](chapters/ch43-infra) |

### Part VI: Models in Depth (L5)

| Ch | Chapter | Lab | Folder |
| --- | --- | --- | --- |
| 44 | Transformer internals: build a GPT | nanoGPT-style model trained on a small corpus | [`ch44-gpt-from-scratch`](chapters/ch44-gpt-from-scratch) |
| 45 | Fine-tuning: SFT, LoRA, QLoRA | LoRA fine-tune vs prompted baseline on your eval | [`ch45-fine-tuning`](chapters/ch45-fine-tuning) |
| 46 | Preference tuning and RL | DPO, then GRPO with a code verifier | [`ch46-preference-rl`](chapters/ch46-preference-rl) |
| 47 | Data for models | Synthetic data with dedup and decontamination | [`ch47-model-data`](chapters/ch47-model-data) |
| 48 | Distillation and small models | Distil the ticket router into a 1B model | [`ch48-distillation`](chapters/ch48-distillation) |
| 49 | Inference and serving | vLLM load test with throughput and cost report | [`ch49-serving`](chapters/ch49-serving) |
| 50 | Hardware and compute | GPU sizing calculator | [`ch50-hardware`](chapters/ch50-hardware) |
| 51 | Multimodal and generative media | Fine-tune a small vision-language model | [`ch51-multimodal-models`](chapters/ch51-multimodal-models) |
| 52 | On-device and edge AI | Run Spoke's classifier in the browser with WebGPU | [`ch52-edge`](chapters/ch52-edge) |
| 53 | Interpretability basics | Probe and steer a small model (L5 capstone) | [`ch53-interpretability`](chapters/ch53-interpretability) |

### Part VII: Architecture and Leadership (L6)

| Ch | Chapter | Lab | Folder |
| --- | --- | --- | --- |
| 54 | Reference architectures for AI systems | Architecture review of Spoke at 1M users | [`ch54-architecture`](chapters/ch54-architecture) |
| 55 | Platforms and enablement | Golden-path template for a new AI feature | [`ch55-platform`](chapters/ch55-platform) |
| 56 | Agent identity, permissions and trust | Delegated OAuth with scoped, short-lived tokens | [`ch56-agent-identity`](chapters/ch56-agent-identity) |
| 57 | Regulation and governance | AI risk register and EU AI Act classification | [`ch57-governance`](chapters/ch57-governance) |
| 58 | Safety and alignment literacy | Read and summarise a frontier safety framework | [`ch58-safety`](chapters/ch58-safety) |
| 59 | From research to roadmap | One-page research brief turned into a bet | [`ch59-research`](chapters/ch59-research) |
| 60 | Strategy and economics | Unit-economics model for an AI feature | [`ch60-economics`](chapters/ch60-economics) |
| 61 | Leading the practice | Company AI platform proposal (L6 capstone) | [`ch61-leadership`](chapters/ch61-leadership) |

### Part VIII: The Product Builder Track (P)

| Ch | Chapter | Lab | Folder |
| --- | --- | --- | --- |
| 62 | Finding the right problem | One-afternoon feasibility check on 20 real examples | [`ch62-problem`](chapters/ch62-problem) |
| 63 | Specs as evals, and prototypes in a day | Spec written as an eval suite | [`ch63-specs-evals`](chapters/ch63-specs-evals) |
| 64 | UX for AI and agents | Approval, undo and progress patterns in the UI | [`ch64-ux`](chapters/ch64-ux) |
| 65 | Pricing, feedback loops and trust | Cost-per-task and margin model | [`ch65-pricing`](chapters/ch65-pricing) |
| 66 | Launch, measure and defend | Launch checklist and metrics dashboard (Product capstone) | [`ch66-launch`](chapters/ch66-launch) |

## Licence

Code: MIT (see `LICENSE`). Book text and figures: CC BY-NC 4.0 (proposed).
