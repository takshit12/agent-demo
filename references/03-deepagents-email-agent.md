# Deep Agents samples — `email_agent` & deployable `deep_agent` (verbatim)

Source: [github.com/langchain-samples/deepagents-with-langsmith](https://github.com/langchain-samples/deepagents-with-langsmith)
(real title: *"Deep Agents Workshop"*). Files fetched as raw bytes, verbatim. Verified 2026-06-07.

> **Correction:** the email sample's tool is **`send_email`**, not `draft_email` (`draft_email`
> appears 0 times in the repo). The model *drafts in conversation*; the only executable tool sends,
> and it is gated by `interrupt_on={"send_email": True}` (human-in-the-loop).

## `agents/email_agent/agent.py` (verbatim, key parts)

```python
from pathlib import Path
from deepagents import create_deep_agent
from deepagents.backends import CompositeBackend, ContextHubBackend, StateBackend
from langchain_core.tools import tool

@tool
def send_email(recipient: str, subject: str, body: str) -> bool:
    """Send an email through Gmail using Agent Auth OAuth. ..."""
    # ... builds a MIME message, gets an OAuth token via LangChain "Agent Auth", POSTs to Gmail API ...
    return status == 200

def backend_factory(_rt):
    return CompositeBackend(
        default=StateBackend(),
        routes={"/memories/": ContextHubBackend("-/email-agent")},
    )

agent = create_deep_agent(
    model="anthropic:claude-sonnet-4-6",
    system_prompt=Path(__file__).with_name("AGENTS.md").read_text(encoding="utf-8"),
    tools=[send_email],
    backend=backend_factory,
    interrupt_on={"send_email": True},
)
```

`agents/email_agent/AGENTS.md` (the real system prompt) is a short "Email Drafter Agent" spec: understand audience → draft subject+body → call `send_email` to send → runtime interrupts before send for human approval → use `/memories/` for durable prefs.

A safe, credential-free adaptation is in [`../examples/deepagents_email_agent/`](../examples/deepagents_email_agent/).

## Deployable `agents/deep_agent/` — the convention layout

```
deep_agent/
├── agent.py          # create_deep_agent(...)
├── AGENTS.md         # system prompt / identity (loaded as memory)
├── deepagents.toml   # deploy config
└── skills/
    ├── linkedin-post/
    └── twitter-post/
```

`deepagents.toml` (verbatim schema):

```toml
[agent]
name = "capitalone-deep-agent"
model = "openai:gpt-4.1-mini"
```

`deep_agent/agent.py` shows the fuller harness (verbatim highlights):

```python
from deepagents import create_deep_agent
from deepagents.backends import CompositeBackend, FilesystemBackend, StoreBackend
from langchain_core.tools import tool
from tavily import TavilyClient

research_subagent = {
    "name": "research-agent",
    "description": "Delegate research tasks. Give one topic at a time.",
    "system_prompt": "You are a research assistant. ...",
    "tools": [tavily_search],
}

def backend_factory(rt):
    return CompositeBackend(
        default=FilesystemBackend(root_dir=AGENT_DIR, virtual_mode=True),
        routes={"/memories/": StoreBackend()},
    )

agent = create_deep_agent(
    model=model,
    tools=[tavily_search],
    system_prompt="You are an expert research assistant.",
    memory=["./AGENTS.md"],
    skills=["./skills/"],
    subagents=[research_subagent],
    backend=backend_factory,
    interrupt_on={"write_file": True, "edit_file": True},
)
```

## Repo facts

- Setup: `uv sync` → `cp .env.example .env` → `uv run jupyter notebook notebooks/workshop.ipynb`.
- Keys: `OPENAI_API_KEY`, `LANGSMITH_API_KEY`, `TAVILY_API_KEY`.
- Deploy tooling: `uv tool install deepagents-cli` and `uv tool install 'langgraph-cli[inmem]'`.
- Deploy needs an `lsv2_sk_...` **service** key (not an `lsv2_pt_...` personal token).

## Honesty flags

- The README does **not** mention `LANGSMITH_TRACING` (tracing is enabled in the notebook, Part 3).
- `subagents/`, `user/`, `mcp.json` directories do **not** appear in this repo's READMEs; subagents are passed in code via `subagents=[...]`.
