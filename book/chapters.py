# (part_id, part_title, level_tag, color, [ (title, pages, lab, folder) ])
PARTS = [
 ("I","Foundations","L0","#64748B",[
  ("What AI is, and how to use it responsibly",20,"Prompt-comparison diary across three assistants","ch01-ai-literacy"),
  ("Python and tooling for AI engineers",24,"uv project with a typed CLI, tests and a GitHub Action","ch02-python-tooling"),
  ("Software engineering for AI systems",20,"FastAPI service with a bounded queue, timeouts, retries and tests for nondeterministic output","ch02b-swe-for-ai"),
  ("The math you actually need",20,"Vectors, cosine similarity and gradient descent in NumPy","ch03-math"),
  ("Data foundations",16,"Clean, join and split a messy service-ticket export","ch04-data"),
  ("Classical machine learning",20,"scikit-learn churn classifier with honest metrics","ch05-classical-ml"),
  ("Deep learning basics",24,"Digit reader in NumPy, with the PyTorch version beside it (L0 capstone)","ch06-deep-learning"),
 ]),
 ("II","Working with LLMs","L1","#2563EB",[
  ("How LLMs work",28,"Tokenizer, attention and sampling in NumPy on the shop's pages","ch07-how-llms-work"),
  ("Choosing a model",14,"Same task across three models with cost and latency logged","ch08-choosing-models"),
  ("Prompt engineering with a test set",18,"30-case prompt test set and a scoring script","ch09-prompting"),
  ("Context engineering",16,"Context budgeter that orders and compacts a window","ch10-context"),
  ("Model APIs in real code",22,"Provider-neutral client: retries, fallback, breaker, cache, cost ledger, streaming","ch11-model-apis"),
  ("Structured outputs and tool calling",18,"Invoice extraction to checked JSON, and a refund tool","ch12-structured-output"),
  ("Multimodal basics",14,"Screenshot questions by resolution, and PDF routing","ch13-multimodal"),
  ("Running models locally",16,"Local model behind the same interface (L1 capstone CLI)","ch14-local-models"),
 ]),
 ("III","Building AI Applications","L2","#0D9488",[
  ("Embeddings and semantic search",18,"Embed and search the help center; keyword vs meaning, measured","ch15-embeddings"),
  ("Retrieval stores",14,"Same index in pgvector and Qdrant; filters, compression and a benchmark","ch16-vector-stores"),
  ("Data pipelines for AI",16,"Incremental ingestion with change detection, dedup and freshness SLAs","ch16b-data-pipelines"),
  ("RAG from first principles",30,"Measured RAG pipeline with a recall@5 ≥ 0.80 pass bar","ch17-rag"),
  ("Advanced retrieval",20,"Contextual retrieval, ColPali and a small GraphRAG","ch18-advanced-retrieval"),
  ("Search quality: query understanding and ranking",18,"Query router, nDCG@10 eval and a learned ranker","ch18b-search-quality"),
  ("Tools in applications and text-to-SQL",16,"Guarded text-to-SQL over the Spoke database","ch19-tools-sql"),
  ("Conversation state and memory",12,"Session summaries and a forgettable user memory","ch20-memory"),
  ("Interfaces for AI apps",20,"Streaming web UI with sources, stop and feedback","ch21-ui"),
  ("Voice and real-time apps",14,"Voice FAQ bot with a latency budget","ch22-voice"),
  ("Prototyping fast, and when to stop",10,"Prototype in an app builder, then port it (L2 capstone)","ch23-prototyping"),
 ]),
 ("IV","Agents and Agentic Systems","L3","#7C3AED",[
  ("Agent fundamentals and workflow patterns",24,"The five workflow patterns in 200 lines each","ch24-agent-patterns"),
  ("Designing tools models use well",16,"Refactor 12 overlapping tools into 4 good ones","ch25-tool-design"),
  ("Model Context Protocol",24,"MCP server with OAuth for the Spoke order API","ch26-mcp"),
  ("Agent Skills and AGENTS.md",12,"A skill that encodes the refund procedure","ch27-skills"),
  ("Multi-agent systems and A2A",16,"Subagent research system with an A2A agent card","ch28-multi-agent"),
  ("Agent frameworks and durable execution",18,"A durable executor, then the same workflow in LangGraph","ch29-frameworks"),
  ("Memory and long-horizon work",12,"Resumable agent with file-based notes","ch30-long-horizon"),
  ("Evaluating and debugging agents",20,"Trajectory evals, tool-call accuracy and replayable agent traces","ch30b-agent-evals"),
  ("Coding agents and AI-assisted engineering",18,"Fix a failing spec with a coding agent, then gate its diff","ch31-coding-agents"),
  ("Computer use and browser agents",12,"Browser agent that files a warranty claim","ch32-computer-use"),
  ("Humans in the loop",12,"Approval gates and audit log (L3 capstone)","ch33-human-in-loop"),
 ]),
 ("V","Production AI Engineering","L4","#DC2626",[
  ("Error analysis",20,"Label 100 traces and build a failure taxonomy","ch34-error-analysis"),
  ("Building evals that gate releases",26,"Golden set, assertions and a calibrated LLM judge","ch35-evals"),
  ("Observability and tracing",18,"OpenTelemetry GenAI traces into Langfuse or Phoenix","ch36-observability"),
  ("LLMOps and delivery",16,"Eval gate in CI with canary release","ch37-llmops"),
  ("Cost and latency engineering",18,"Halve cost with routing and caching at equal quality","ch38-cost-latency"),
  ("Caching at every layer",12,"Prompt, semantic and result caches with hit-rate and staleness metrics","ch38b-caching"),
  ("Reliability",14,"Fallbacks, timeouts and an incident runbook","ch39-reliability"),
  ("Multi-tenant AI products",14,"Per-tenant quotas, rate limits, cost attribution and data isolation","ch39b-multi-tenant"),
  ("Online experiments for AI features",14,"A/B test two prompts with guardrail metrics and a stopping rule","ch39c-experiments"),
  ("AI security",26,"Threat-model and red-team the Spoke agent","ch40-security"),
  ("Guardrails",12,"Card redaction, graded injection guard, answers checked against facts","ch41-guardrails"),
  ("Privacy and compliance",10,"Data map, redaction at ingestion, deletion through lineage","ch42-privacy"),
  ("Infrastructure for AI services",16,"Health checks, a container, sizing and GPU break-even (L4 capstone)","ch43-infra"),
  ("Incidents and postmortems",16,"A postmortem from traces and regression cases from public AI failures","ch43b-incidents"),
 ]),
 ("VI","Models in Depth","L5","#EA580C",[
  ("Transformer internals: build a GPT",28,"A small GPT trained from scratch on the help pages","ch44-gpt-from-scratch"),
  ("Fine-tuning: SFT, LoRA, QLoRA",22,"Full, LoRA and QLoRA fine-tunes against a prompted baseline","ch45-fine-tuning"),
  ("Embedding and reranker tuning",14,"Contrastive tuning and hard negatives, measured against BM25","ch45b-embedding-tuning"),
  ("Preference tuning and RL: DPO, GRPO",20,"DPO on staff corrections, then GRPO with a checker, and reward hacking","ch46-preference-rl"),
  ("Data for models",12,"Synthetic data with dedup and decontamination","ch47-model-data"),
  ("Distillation and small models",10,"Distill the ticket router into a student a quarter of its size","ch48-distillation"),
  ("Inference and serving",22,"KV cache, static vs continuous batching, and int8 weights","ch49-serving"),
  ("Experiment tracking and MLOps",14,"Tracked runs, model registry and drift monitor for the ticket router","ch49b-mlops"),
  ("Hardware and compute",14,"GPU sizing calculator","ch50-hardware"),
  ("Multimodal and generative media",12,"Fine-tune a small vision-language model","ch51-multimodal-models"),
  ("On-device and edge AI",10,"Run the distilled router in the browser, with a parity test","ch52-edge"),
  ("Interpretability basics",10,"Probe and steer a small model (L5 capstone)","ch53-interpretability"),
 ]),
 ("VII","Architecture and Leadership","L6","#0F172A",[
  ("Reference architectures for AI systems",22,"Architecture review of Spoke at 1M users","ch54-architecture"),
  ("Platforms and enablement",14,"Golden-path template for a new AI feature","ch55-platform"),
  ("Agent identity, permissions and trust",12,"Delegated OAuth with scoped, short-lived tokens","ch56-agent-identity"),
  ("Regulation and governance",16,"AI risk register and EU AI Act classification","ch57-governance"),
  ("Safety and alignment literacy",10,"Read and summarize a frontier safety framework","ch58-safety"),
  ("From research to roadmap",10,"One-page research brief turned into a bet","ch59-research"),
  ("Strategy and economics",14,"Unit-economics model for an AI feature","ch60-economics"),
  ("Leading the practice",10,"Company AI platform proposal (L6 capstone)","ch61-leadership"),
 ]),
 ("VIII","The Product Builder Track","P","#DB2777",[
  ("Finding the right problem",14,"One-afternoon feasibility check on 20 real examples","ch62-problem"),
  ("Specs as evals, and prototypes in a day",16,"Spec written as an eval suite","ch63-specs-evals"),
  ("UX for AI and agents",16,"Approval, undo and progress patterns in the UI","ch64-ux"),
  ("Pricing, feedback loops and trust",14,"Cost-per-task and margin model","ch65-pricing"),
  ("Launch, measure and defend",12,"Launch checklist and metrics dashboard (Product capstone)","ch66-launch"),
 ]),
 ("IX","Getting Hired","Career","#334155",[
  ("What companies test, and how to show it",12,"Map your work to a real job posting and close the gaps","ch67-hiring-map"),
  ("AI system design interviews: eight worked designs",30,"Design, size and defend a support agent for 1M users","ch68-system-design"),
  ("Coding rounds and take-homes",16,"Build a RAG service with evals in 60 minutes","ch69-coding-rounds"),
  ("A portfolio that proves skill",10,"Publish three capstones with eval reports and demo videos","ch70-portfolio"),
 ]),
]
SPECIAL = [
 ("Voice and real-time AI","Phone agent that books appointments"),
 ("Vision and document AI","Invoice extraction at 98% field accuracy"),
 ("Search and recommendation","Personalised search with an A/B test"),
 ("AI security and red teaming","Red-team report on a real agent"),
 ("AI for data and analytics","Analytics agent for a finance team"),
 ("ML and AI platform engineering","Self-serve model platform"),
 ("Research engineering","Reproduce a recent paper result"),
 ("Robotics and embodied AI","Arm that follows instructions in sim"),
 ("Domain AI: health, finance, legal","Expert-validated assistant"),
]
SPECIAL_PAGES = 10
APPENDICES = [
 ("A","Decision guides",14),("B","Anti-patterns and fixes",10),("C","Standards and regulation",10),
 ("D","Hiring skills matrix",8),("E","Your first 90 days",6),
 ("F","Model and tool landscape (updated quarterly)",12),("G","Glossary",10),("H","Resource library",8),("I","Setup and API keys",8),
]
FRONT = 18

def numbered():
    """Yield (n, part_id, part_title, level, color, title, pages, lab, folder) with sequential numbers."""
    n = 0
    for pid, t, l, c, chs in PARTS:
        for title, pages, lab, f in chs:
            n += 1
            slug = f.split("-", 1)[1]
            yield n, pid, t, l, c, title, pages, lab, f"ch{n:02d}-{slug}"

def page_starts():
    """Planned first page of every part and chapter, from the page budget."""
    p, parts, chs = 1, {}, {}
    n = 0
    for pid, t, l, c, cl in PARTS:
        parts[pid] = p; p += 2
        for ch in cl:
            n += 1; chs[n] = p; p += ch[1]
    return parts, chs, p
