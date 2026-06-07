# LangSmith Fleet — "Export to code" (verified notes)

Sources: [docs.langchain.com/langsmith/fleet/code](https://docs.langchain.com/langsmith/fleet/code) ·
[github.com/langchain-ai/fleet-deepagents-export](https://github.com/langchain-ai/fleet-deepagents-export) ·
PyPI. Verified 2026-06-07 from raw files.

**`fleet-deepagents-export`** — **IS a real PyPI package**, latest **0.0.1**, `requires_python >=3.11`.
`pip install fleet-deepagents-export`. (Canonical repo name is **plural**; singular redirects.)

> A `>=0.1` pin would install **nothing** (0.0.1 < 0.1). Use `>=0.0.1`.

## What Fleet "Export to code" is

> "Download your agent's configuration and run it locally as a self-contained Python project using the fleet-deepagents-export package."

## Workflow (verbatim commands)

```bash
# 1. Copy the starter project
git clone https://github.com/langchain-ai/fleet-deepagents-export.git
cp -R fleet-deepagents-export/examples/template-agent my-agent
cd my-agent

# 2. Export from the LangSmith UI as a .zip, then:
unzip path/to/my-export.zip -d fleet/

# 3. Configure env (LANGSMITH_*_ID values live in fleet/config.json under "metadata")
cp .env.example .env

# 4. Install + run
make setup    # uv sync
make dev      # LangGraph Studio (browser)  ->  uv run langgraph dev --allow-blocking
make run      # terminal REPL               ->  uv run python cli.py

# Re-export later:
rm -rf fleet && unzip path/to/my-new-export.zip -d fleet/
```

## Exported `.zip` contents (dropped into `fleet/`)

- `AGENTS.md` — system prompt
- `config.json` — model config + workspace metadata (`tenant_id`, `organization_id`, `ls_user_id`)
- `tools.json` — MCP server connections
- `subagents/` (optional), `skills/` (optional)

**There is no `deepagents.toml` in a Fleet export** — that file belongs to a *deployable deep agent*, a different thing.

## Template `agent.py` (verbatim)

```python
from custom_middleware import custom_middleware
from custom_tools import custom_tools
from deepagents import create_deep_agent
from fleet_deepagents_export import StaticSkillsLoader, load_agent_components

async def graph(runtime):
    components = await load_agent_components(FLEET_DIR)   # async; reads fleet/
    model = components.pop("model")                       # from fleet/config.json
    components["tools"] = list(components["tools"]) + list(custom_tools)
    if _SKILL_LOADER.files:
        components["skills"] = _SKILL_LOADER.skill_paths
    return create_deep_agent(
        model=model,
        middleware=[_SKILL_LOADER, *custom_middleware],
        **components,
    ).with_config({"recursion_limit": 1000})
```

`load_agent_components` (async) and `StaticSkillsLoader` are imported `from fleet_deepagents_export import ...`; defined in `src/fleet_deepagents_export/builder.py` and `skills.py`.

A full reference copy of the template (with `cli.py`, `Makefile`, `langgraph.json`, extension files) is in [`../06-langsmith/deploy/fleet_export_template/`](../06-langsmith/deploy/fleet_export_template/).

## Honesty flags

- The package is **both** pip-installable **and** a clone-template; the template depends on the package, so an exported project's deps **should** include `fleet-deepagents-export`.
- The upstream README's install fence is literally mistyped ` ```bas `.
