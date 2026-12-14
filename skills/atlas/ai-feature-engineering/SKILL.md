---
name: ai-feature-engineering
description: Use a model where it adds judgement, keep a deterministic path when it fails, and measure quality instead of trusting a demo. Use when working on AI-20 concerns in the Skills Directory repository; 12 verified sources, this app's gates and its anti-patterns.
license: CC-BY-4.0
version: "1.0.0"
metadata:
  pack: AI-20
  areas: T13, R7
  domain-master: skills/ai-ml-engineering/SKILL.md
---

# AI features: prompting, evals and fallbacks

Use a model where it adds judgement, keep a deterministic path when it fails, and measure quality instead of trusting a demo.

## When to use this

- Adding a model call to the planner or the catalogue.
- Changing a prompt, a model or a context budget.
- A model output is wrong, slow, expensive or unavailable.

## What this app already does

- `planner/ai.py` wraps the provider; with no key the product still works from the deterministic engine, and the UI says which source wrote each section.
- `planner/compose.py` merges model sections with framework text and records warnings per section; `planner/tests/test_ai.py` drives the failure modes.
- The catalogue ships no model at runtime: it is a static bundle, and adding one would break the offline and no-third-party promises.

## Procedure

1. Decide what the model may decide and what must stay deterministic; write it down.
2. Design the prompt with the context, the schema of the answer and one example of failure.
3. Constrain the output (JSON schema or section tags) and validate before use.
4. Budget: tokens, latency and cost per plan; degrade to framework text on timeout.
5. Evaluate on a fixed set of ideas, comparing sections against the deterministic baseline.
6. Record which sections came from the model, and let the user see it.

## Gates — none of these may fail

```console
python3 -m unittest discover -s planner/tests -t .
python3 -m unittest planner.tests.test_ai
```

## Anti-patterns in this app

- A model call on the critical path with no fallback.
- Prompt changes with no evaluation, justified by 'it looks better'.
- Sending personal data to a provider without a documented basis.

## Sources — 12 verified repositories

| Repository | Licence | State | Verified | What it is |
|---|---|---|---|---|
| [`mlflow/mlflow`](https://github.com/mlflow/mlflow) | Apache-2.0 (permissive) | active | 2026-12-10 | The open source AI engineering platform for agents, LLMs, and ML models. MLflow enables teams of all sizes to… |
| [`explodinggradients/ragas`](https://github.com/explodinggradients/ragas) | Apache-2.0 (permissive) | active | 2026-12-10 | Supercharge Your LLM Application Evaluations 🚀 |
| [`stanfordnlp/dspy`](https://github.com/stanfordnlp/dspy) | MIT (permissive) | active | 2026-12-10 | DSPy: The framework for programming—not prompting—language models |
| [`BerriAI/litellm`](https://github.com/BerriAI/litellm) | NOASSERTION (unclear) | active | 2026-12-10 | The fastest, litest AI Gateway. Rust core with Python SDK. Call 100+ LLM APIs in OpenAI (or native) format… |
| [`bentoml/BentoML`](https://github.com/bentoml/BentoML) | Apache-2.0 (permissive) | active | 2026-12-10 | The easiest way to serve AI apps and models - Build Model Inference APIs, Job queues, LLM apps, Multi-model… |
| [`evidentlyai/evidently`](https://github.com/evidentlyai/evidently) | Apache-2.0 (permissive) | active | 2026-12-10 | Evidently is ​​an open-source ML and LLM observability framework. Evaluate, test, and monitor any AI-powered… |
| [`openai/openai-cookbook`](https://github.com/openai/openai-cookbook) | MIT (permissive) | active | 2026-12-10 | Examples and guides for using the OpenAI API |
| [`huggingface/transformers`](https://github.com/huggingface/transformers) | Apache-2.0 (permissive) | active | 2026-12-10 | 🤗 Transformers: the model-definition framework for state-of-the-art machine learning models in text, vision,… |
| [`vllm-project/vllm`](https://github.com/vllm-project/vllm) | Apache-2.0 (permissive) | active | 2026-12-10 | A high-throughput and memory-efficient inference and serving engine for LLMs |
| [`deepset-ai/haystack`](https://github.com/deepset-ai/haystack) | Apache-2.0 (permissive) | active | 2026-12-10 | Open-source AI orchestration framework for building context-engineered, production-ready LLM applications.… |
| [`langchain-ai/langchain`](https://github.com/langchain-ai/langchain) | MIT (permissive) | active | 2026-12-10 | The agent engineering platform. |
| [`run-llama/llama_index`](https://github.com/run-llama/llama_index) | MIT (permissive) | active | 2026-12-10 | LlamaIndex is the document processing platform for AI |

These are catalogue rows verified on 2026-12-10; the licence shown is what GitHub reports. Read a licence before copying code, and prefer the repository's own documentation over any summary. The generic method for this discipline is [`skills/ai-ml-engineering/SKILL.md`](../../ai-ml-engineering/SKILL.md); this file is the app-specific procedure derived from it and from these sources.

---

Generated by `tools/build_atlas.py` from `tools/atlas_source.py` and `app/data/catalogue.json`. Do not edit by hand.
