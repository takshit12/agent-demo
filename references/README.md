# References — verified source notes (June 2026)

Offline-friendly notes distilled from the primary sources for this workshop, captured and
cross-checked on **2026-06-07**. Every API name, import, and CLI command below was verified
against live docs / PyPI / GitHub raw files — verbatim where it matters, with explicit
honesty flags where a source could not confirm something.

Use these as the ground truth if connectivity is flaky during the session, or to answer
"is that API actually real?" questions on the spot.

| File | Covers | Key primary sources |
|------|--------|---------------------|
| [01-google-adk-and-agents-cli.md](01-google-adk-and-agents-cli.md) | Google ADK (`LlmAgent`, `Workflow`, `Runner`) + `agents-cli` lifecycle | adk.dev · google.github.io/agents-cli · PyPI |
| [02-deepagents.md](02-deepagents.md) | `create_deep_agent`, built-in tools, store-backed memory, comparison table | docs.langchain.com/oss/python/deepagents |
| [03-deepagents-research-agent.md](03-deepagents-research-agent.md) | The deep-research agent (`deep_agent`): planning, subagents, virtual FS, long-term memory, middleware, skills, Context Hub | docs.langchain.com/oss/python/deepagents |
| [04-langgraph.md](04-langgraph.md) | StateGraph internals, `create_agent` (prebuilt ReAct), checkpointers | docs.langchain.com/oss/python/langgraph |
| [05-fleet-export-to-code.md](05-fleet-export-to-code.md) | Fleet "Export to code" workflow + template `agent.py` (verbatim) | docs.langchain.com/langsmith/fleet · github.com/langchain-ai/fleet-deepagents-export |
| [06-langsmith-and-agno.md](06-langsmith-and-agno.md) | `@traceable`, `evaluate()`, datasets/feedback, Agno memory layers | docs.langchain.com/langsmith · docs.agno.com |

## Headline corrections baked into the notebook

1. **`fleet-deepagents-export` is `0.0.1` on PyPI** — a `>=0.1` pin installs nothing. Use `>=0.0.1`.
2. **Use `langchain.agents.create_agent`** as the prebuilt ReAct agent. The older `langgraph.prebuilt.create_react_agent` is deprecated in LangGraph 1.x (`prompt=` → `system_prompt=`); it still imports but warns.
3. **Use `InMemorySaver`** (LangGraph 1.x), not `MemorySaver` (the v0 name).
4. **Deep Agents long-term memory** routes `/memories/` to a `StoreBackend` inside a `CompositeBackend`, paired with `memory=["/memories/preferences.md"]` + `store=` — the `MemoryMiddleware` injects that file into every prompt so a later session recalls it (context7-confirmed).
5. **A Fleet export contains `AGENTS.md` + `config.json` + `tools.json`** (no `deepagents.toml`); a *deployable deep agent* is the one that uses `deepagents.toml` + `AGENTS.md`.
6. **LangSmith evaluators take `(inputs, outputs, reference_outputs)`** and `create_examples(examples=[{"inputs":..,"outputs":..}])` (current SDK ≥ 0.2; the old `(run, example)` form still works).
7. Several `langchain-ai.github.io/langgraph` and `docs.smith.langchain.com` URLs now **redirect to `docs.langchain.com`**.

> These notes were produced by parallel research sub-agents instructed to quote sources
> verbatim and to flag — never invent — anything a page could not confirm.
