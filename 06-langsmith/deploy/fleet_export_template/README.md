# Fleet → code: export template (reference copy)

A reference copy of the LangSmith **Fleet "Export to code"** starter, from the public,
MIT-licensed [`langchain-ai/fleet-deepagents-export`](https://github.com/langchain-ai/fleet-deepagents-export)
(`examples/template-agent/`). It shows exactly what you get when you take a **visually
built** Fleet agent and own it locally. `agent.py` and `cli.py` here are reproduced verbatim.

## The workflow (verbatim commands)

```bash
# 1. Copy the starter project
git clone https://github.com/langchain-ai/fleet-deepagents-export.git
cp -R fleet-deepagents-export/examples/template-agent my-agent
cd my-agent

# 2. In the LangSmith UI, export your agent as a .zip, then unzip it into fleet/
unzip path/to/my-export.zip -d fleet/

# 3. Configure env (copy tenant_id, organization_id, ls_user_id from fleet/config.json -> metadata)
cp .env.example .env   # then edit

# 4. Install + run
make setup    # uv sync
make dev      # LangGraph Studio (browser UI)  ->  uv run langgraph dev --allow-blocking
make run      # terminal REPL                   ->  uv run python cli.py

# Re-export later:
rm -rf fleet && unzip path/to/my-new-export.zip -d fleet/
```

## What's here

| File | Role |
|------|------|
| `agent.py` | Builds the graph via `load_agent_components(FLEET_DIR)` + `create_deep_agent(...)`. **Don't edit** — re-exports overwrite `fleet/` but leave your extension files alone. |
| `cli.py` | Terminal REPL (`make run`). |
| `custom_tools.py` | Add code-defined `@tool`s here (appended to the `fleet/tools.json` tools). |
| `custom_middleware.py` | Wrap the agent loop (logging, guardrails). |
| `custom_skills/` | Drop `<skill>/SKILL.md` files here. |
| `fleet/` | Where your exported `.zip` contents go (`AGENTS.md`, `config.json`, `tools.json`, optional `subagents/`, `skills/`). |
| `langgraph.json`, `Makefile`, `.env.example` | LangGraph project registration + commands + env template. |

> `fleet-deepagents-export` **is** a real PyPI package (v0.0.1, `pip install fleet-deepagents-export`),
> but the recommended path is cloning this template — it already depends on the package.
> A Fleet export contains **no `deepagents.toml`**; that file belongs to a *deployable deep
> agent* (see the runnable deep-research agent in [`04-deepagents/`](../../../04-deepagents/), which
> ships a `deepagents.toml`), which is a different thing.
