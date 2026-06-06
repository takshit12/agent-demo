# References — verified source notes (June 2026)

Offline-friendly notes distilled from the primary sources for this workshop, captured and
cross-checked on **2026-06-07**. Every API name, import, and CLI command below was verified
against live docs / PyPI / GitHub raw files — verbatim where it matters, with explicit
honesty flags where a source could not confirm something.

Use these as the ground truth if connectivity is flaky during the session, or to answer
"is that API actually real?" questions on the spot.

| File | Covers | Key primary sources |
|------|--------|---------------------|
| [01-google-adk-and-agents-cli.md](01-google-adk-and-agents-cli.md) | Google ADK (`LlmAgent`, `SequentialAgent`, `Runner`) + `agents-cli` lifecycle | adk.dev · google.github.io/agents-cli · PyPI |
| [02-deepagents.md](02-deepagents.md) | `create_deep_agent`, built-in tools, store-backed memory, comparison table | docs.langchain.com/oss/python/deepagents |
| [03-deepagents-email-agent.md](03-deepagents-email-agent.md) | The real `email_agent` (verbatim) + deployable `deep_agent` layout | github.com/langchain-samples/deepagents-with-langsmith |
| [04-langgraph.md](04-langgraph.md) | StateGraph internals, `create_react_agent` → `create_agent`, checkpointers | docs.langchain.com/oss/python/langgraph |
| [05-fleet-export-to-code.md](05-fleet-export-to-code.md) | Fleet "Export to code" workflow + template `agent.py` (verbatim) | docs.langchain.com/langsmith/fleet · github.com/langchain-ai/fleet-deepagents-export |
| [06-langsmith-and-agno.md](06-langsmith-and-agno.md) | `@traceable`, `evaluate()`, datasets/feedback, Agno memory layers | docs.langchain.com/langsmith · docs.agno.com |

## Headline corrections baked into the notebook

1. **`fleet-deepagents-export` is `0.0.1` on PyPI** — a `>=0.1` pin installs nothing. Use `>=0.0.1`.
2. **`create_react_agent` is deprecated** in LangGraph 1.x → `langchain.agents.create_agent` (`prompt=` → `system_prompt=`). The old import still works.
3. **Use `InMemorySaver`** (LangGraph 1.x), not `MemorySaver` (the v0 name).
4. **The email sample's tool is `send_email`** (not `draft_email`), gated by `interrupt_on={"send_email": True}` for human-in-the-loop.
5. **A Fleet export contains `AGENTS.md` + `config.json` + `tools.json`** (no `deepagents.toml`); a *deployable deep agent* is the one that uses `deepagents.toml` + `AGENTS.md`.
6. **LangSmith evaluators take `(inputs, outputs, reference_outputs)`** and `create_examples(examples=[{"inputs":..,"outputs":..}])` (current SDK ≥ 0.2; the old `(run, example)` form still works).
7. Several `langchain-ai.github.io/langgraph` and `docs.smith.langchain.com` URLs now **redirect to `docs.langchain.com`**.

> These notes were produced by parallel research sub-agents instructed to quote sources
> verbatim and to flag — never invent — anything a page could not confirm.
