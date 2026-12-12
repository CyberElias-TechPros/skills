---
name: ai-ml-engineering
description: Use when building features that depend on models — retrieval and embeddings, prompt engineering, fine-tuning, evaluation and regression testing, cost and latency control, and the security of AI systems. Synthesised from eight agent skills on LLM application development and AI security.
license: CC-BY-4.0
version: "1.0.0"
---

# AI and ML engineering — master skill

A model is a dependency with non-deterministic behaviour. Treat it like one: bound it, measure it,
version it, and have a plan for the day it changes underneath you.

## When to use this

- Adding any generative or predictive capability.
- Changing a model, prompt, retrieval strategy or embedding model.
- Reviewing an AI feature before launch, or investigating quality drift.

## Decide before you build

| Question | Consequence |
| --- | --- |
| Can a rules engine or search do this? | Usually yes; deterministic beats probabilistic |
| Is the output consequential (money, health, legal, safety)? | Human-in-the-loop, disclosure, audit trail |
| Does it need private data? | Retrieval, not fine-tuning, until proven otherwise |
| What is the failure mode the user sees? | Design the fallback before the happy path |
| What does one request cost, and who pays? | Token budget per user and per feature |

## Retrieval (RAG) done properly

1. **Chunk by meaning**, not by character count: headings, sections, table boundaries.
2. **Keep metadata** (source, date, section, permissions) and filter on it *before* similarity search.
3. **Hybrid search**: lexical (BM25) plus dense vectors; pure embeddings miss exact identifiers.
4. **Rerank** the top 20–50 candidates; it is the cheapest quality win available.
5. **Ground the answer** with citations to retrieved chunks; refuse when nothing relevant is found.
6. **Evaluate retrieval separately** from generation: recall@k first, answer quality second.
7. **Respect permissions at retrieval time** — a vector store does not know your authorisation model.

## Embeddings

- Changing the embedding model requires **re-embedding the whole corpus**; plan for it as a migration.
- Normalise dimensions and distance metric to the model's training; do not mix models in one index.
- Store the model name and version alongside every vector.
- Deduplicate before embedding; duplicates crowd out diversity in results.

## Prompts and models

- Prompts are code: versioned, reviewed, tested, and never edited in production consoles.
- Keep the system prompt and the user content structurally separate; never concatenate untrusted text
  into instructions.
- Constrain output: schema, enum, maximum length; validate and reject rather than parse hopefully.
- Prefer the smallest model that passes the eval; escalate only on measured need.
- Record model, version, temperature and prompt hash with every response you may need to explain.

## Evaluation and regression

- Build **your own eval set** from real failures: 50–200 cases, labelled, versioned.
- Automated scoring for what can be scored (schema validity, retrieval hit, factual match); human
  review for tone and judgement, sampled.
- **Every prompt or model change runs the eval in CI**, with a pass threshold and a regression gate.
- Track: task success, refusal correctness, hallucination rate, latency p50/p95, cost per request.
- Run **red-team cases** for injection, jailbreak, data exfiltration, unsafe output.

## Cost and latency

- Budget tokens per request and per user per day; enforce, do not hope.
- Cache deterministic sub-calls and retrieved context.
- Stream user-facing output; batch offline work.
- Watch the tail: a 20s p99 is a product bug even if p50 is 300ms.
- Alert at 50/80/100% of spend; degrade gracefully (smaller model, shorter context, queue).

## AI security

- **Prompt injection is the default**, not the exception: assume retrieved content and user input can
  contain instructions.
- Never let model output directly trigger a privileged action; require a validated intent, a
  confirmation boundary and an audit entry.
- Strip or mask PII before sending to a third-party provider; know their retention and training terms.
- Treat the vector store as a data store: access controls, deletion propagation, tenant isolation.
- Log what the model saw and did for any consequential action; you will need it in an incident.

## Governance

- Disclose AI use where the user would reasonably expect a human.
- Record the intended use, known limitations and refusal policy.
- Know your regulatory classification (EU AI Act and sector rules) before launch, not after.
- Plan for **model deprecation**: providers retire models on notice; keep a fallback and an
  eval-verified migration path.

## Anti-patterns

- Shipping a demo and calling it a feature.
- Judging quality from a handful of anecdotes.
- Fine-tuning to fix what retrieval should solve.
- No fallback when the provider has an incident.
- Unbounded agent permissions with no undo.
- Cost discovered on the invoice.

## Verification

- [ ] Eval set exists, is versioned, and runs in CI with a threshold
- [ ] Retrieval evaluated separately; citations present; refusal path tested
- [ ] Output validated against a schema before use
- [ ] Injection and exfiltration cases in the test suite
- [ ] Token budget and spend alerts configured
- [ ] Fallback model/provider proven
- [ ] Human confirmation on consequential actions; audit log written
- [ ] Disclosure copy reviewed
- [ ] Model deprecation plan documented

## What the merge took from where

- **RAG implementation and embedding strategy** — wshobson/agents.
- **Prompt engineering and fine-tuning** — Jeffallan.
- **Agent regression evals** — Alireza Rezvani.
- **Fine-tuning pipeline depth** — Orchestra Research.
- **AI attack surface (LLM, RAG/vector)** — Claude-BugHunter.
- **Added here** — the cost/latency discipline, the migration rule for embedding models, and the
  bounded-authority pattern for agents.

## Sources

| Source repository | Original skill | Stars | Licence | Vendored copy |
| --- | --- | --- | --- | --- |
| [wshobson/agents](https://github.com/wshobson/agents) | `plugins/llm-application-dev/skills/rag-implementation/SKILL.md` | 43392 | MIT | `sources/wshobson--plugins-llm-application-dev-rag-implementation.md` |
| [wshobson/agents](https://github.com/wshobson/agents) | `plugins/llm-application-dev/skills/embedding-strategies/SKILL.md` | 43392 | MIT | `sources/wshobson--plugins-llm-application-dev-embedding-strategies.md` |
| [elementalsouls/Claude-BugHunter](https://github.com/elementalsouls/Claude-BugHunter) | `skills/hunt-llm-ai/SKILL.md` | 37090 | MIT | `sources/elementalsouls--hunt-llm-ai.md` |
| [elementalsouls/Claude-BugHunter](https://github.com/elementalsouls/Claude-BugHunter) | `skills/hunt-rag-vector/SKILL.md` | 37090 | MIT | `sources/elementalsouls--hunt-rag-vector.md` |
| [alirezarezvani/claude-skills](https://github.com/alirezarezvani/claude-skills) | `engineering/skills/agent-regression-evals/SKILL.md` | 31112 | MIT | `sources/alirezarezvani--engineering-agent-regression-evals.md` |
| [Orchestra-Research/AI-Research-SKILLs](https://github.com/Orchestra-Research/AI-Research-SKILLs) | `06-post-training/trl-fine-tuning/SKILL.md` | 15140 | MIT | `sources/orchestra-research--06-post-training-trl-fine-tuning.md` |
| [Jeffallan/claude-skills](https://github.com/Jeffallan/claude-skills) | `plugin/skills/prompt-engineer/SKILL.md` | 12643 | MIT | `sources/jeffallan--plugin-prompt-engineer.md` |
| [Jeffallan/claude-skills](https://github.com/Jeffallan/claude-skills) | `plugin/skills/fine-tuning-expert/SKILL.md` | 12643 | MIT | `sources/jeffallan--plugin-fine-tuning-expert.md` |

All sources are MIT licensed; full text and copyright notices in [`/THIRD-PARTY-NOTICES.md`](../../THIRD-PARTY-NOTICES.md).

---

## Repository pack (AI-20) — verified 2026-12-10

Twenty links, chosen by hand and checked on the date above. They are pointers, not endorsements: nothing here was executed, and no licence assumption is safe until you read the repository's own file.

| # | Repository | What it is | Licence | State |
|---|---|---|---|---|
| 1 | [openai-cookbook](https://github.com/openai/openai-cookbook) | Reference implementation | MIT | active |
| 2 | [ragas](https://github.com/explodinggradients/ragas) | Testing / evaluation tool | Apache-2.0 | active |
| 3 | [mlflow](https://github.com/mlflow/mlflow) | Framework / library | Apache-2.0 | active |
| 4 | [transformers](https://github.com/huggingface/transformers) | Framework / library | Apache-2.0 | active |
| 5 | [langgraph](https://github.com/langchain-ai/langgraph) | Framework / library | MIT | active |
| 6 | [tensorflow](https://github.com/tensorflow/tensorflow) | Framework / library | Apache-2.0 | active |
| 7 | [langchain](https://github.com/langchain-ai/langchain) | Framework / library | MIT | active |
| 8 | [vllm](https://github.com/vllm-project/vllm) | Framework / library | Apache-2.0 | active |
| 9 | [scikit-learn](https://github.com/scikit-learn/scikit-learn) | Framework / library | BSD-3-Clause | active |
| 10 | [llama_index](https://github.com/run-llama/llama_index) | Framework / library | MIT | active |
| 11 | [Made-With-ML](https://github.com/GokuMohandas/Made-With-ML) | Reference implementation | MIT | active |
| 12 | [pytorch](https://github.com/pytorch/pytorch) | Framework / library | NOASSERTION | active |
| 13 | [litellm](https://github.com/BerriAI/litellm) | Framework / library | NOASSERTION | active |
| 14 | [autogen](https://github.com/microsoft/autogen) | Framework / library | CC-BY-4.0 | archived |
| 15 | [ray](https://github.com/ray-project/ray) | Framework / library | Apache-2.0 | active |
| 16 | [dspy](https://github.com/stanfordnlp/dspy) | Framework / library | MIT | active |
| 17 | [haystack](https://github.com/deepset-ai/haystack) | Framework / library | Apache-2.0 | active |
| 18 | [BentoML](https://github.com/bentoml/BentoML) | Framework / library | Apache-2.0 | active |
| 19 | [evidently](https://github.com/evidentlyai/evidently) | Testing / evaluation tool | Apache-2.0 | active |
| 20 | [fsdl-text-recognizer-project](https://github.com/full-stack-deep-learning/fsdl-text-recognizer-project) | Reference implementation | NO LICENCE | dormant |

Roles that draw on this pack: `C7` `G2`.

Ask the whole directory with `skillrouter ask "…"`, or call the `search_repositories` MCP tool.
