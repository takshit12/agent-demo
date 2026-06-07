# Deep Agents — verified notes

Sources: [overview](https://docs.langchain.com/oss/python/deepagents/overview) ·
[tools](https://docs.langchain.com/oss/python/deepagents/tools) ·
[memory](https://docs.langchain.com/oss/python/deepagents/memory) ·
[comparison](https://docs.langchain.com/oss/python/deepagents/comparison) ·
[github](https://github.com/langchain-ai/deepagents) · PyPI. Verified 2026-06-07.

**`deepagents`** — latest **0.6.8** (Jun 3 2026), Python `>=3.11`. Tagline: *"The batteries-included agent harness."* Built on LangGraph.

## Core API

```python
from deepagents import create_deep_agent

def web_search(query: str) -> str:
    """Search the web for current information about a query and return the top results."""
    ...  # the workshop wires this to Tavily; returns an answer + cited bullets

agent = create_deep_agent(
    model="openai:gpt-4o-mini",          # provider:model string (no documented default — always set it)
    tools=[web_search],                  # plain functions OR @tool; schema inferred from signature+docstring
    system_prompt="You are a research assistant",   # NOTE: system_prompt, NOT instructions
)
agent.invoke({"messages": [{"role": "user", "content": "Research the latest on AI agent frameworks."}]})
```

### Built-in tools (verbatim table)

| Tool | Description |
|------|-------------|
| `ls` | List files in a directory |
| `read_file` | Read file contents (paginated, multimodal) |
| `write_file` | Create new files |
| `edit_file` | Exact string replacements |
| `glob` | Find files by glob |
| `grep` | Search file contents |
| `execute` | Run shell commands (**sandbox backends only**) |
| `task` | Spawn a subagent for a delegated task |
| `write_todos` | Manage a structured todo list |

### Other real kwargs (assembled from docs + sources, not one published signature)

`subagents=[{"name","description","system_prompt","model","tools"}]`, `skills=["/skills/"]`,
`memory=["/memories/AGENTS.md"]`, `backend=`, `store=`, `checkpointer=`, `middleware=`,
`tool_configs=`, `context_schema=`, `interrupt_on={"<tool>": True}` (human-in-the-loop).

## Store-backed cross-session memory

Memory uses **`memory=` + `backend=` + `store=` together** (not one parameter):

```python
from deepagents import create_deep_agent
from deepagents.backends import CompositeBackend, StateBackend, StoreBackend
from deepagents.backends.utils import create_file_data
from langgraph.store.memory import InMemoryStore

store = InMemoryStore()  # use the platform store when deploying to LangSmith
store.put(("research_assistant",), "/memories/preferences.md", create_file_data("## Reader prefs\n- Keep summaries to <=5 bullets\n"))

agent = create_deep_agent(
    model="openai:gpt-4o-mini",
    memory=["/memories/preferences.md"],
    backend=lambda rt: CompositeBackend(
        default=StateBackend(),  # 0.6.8+: do NOT pass `rt` (deprecated, removed in 0.7.0)
        routes={"/memories/": StoreBackend(namespace=lambda rt: ("research_assistant",))},
    ),
    store=store,
)
```

Per-user scoping: `namespace=lambda rt: (rt.server_info.user.identity,)` (verbatim from
the deepagents long-term-memory docs, confirmed via context7).
Note: passing `rt` to `StateBackend(rt)`/`StoreBackend(rt, ...)` is deprecated in deepagents
0.6.8 (removed in 0.7.0) — construct them with no positional runtime; they read state/store
via `get_config()`/`get_store()` at runtime.

## Deep Agents vs Claude Agent SDK (verbatim, drafted 2026-04-16)

| Feature | Deep Agents | Claude Agent SDK |
|---------|-------------|------------------|
| Where the agent runs | Inside a sandbox, or outside executing remotely | Inside a sandbox |
| Execution backend | Pluggable: local, virtual FS, remote sandbox, custom | Local filesystem of its sandbox |
| Model provider | Any (Anthropic, OpenAI, Google, 100+) | Claude (Anthropic, Bedrock, Vertex, Azure) |
| Deployment | Managed in LangSmith, or self-host via `langgraph build` | Self-host; you build server, auth, streaming |
| Multi-tenancy | Built-in: scoped threads, per-user sandboxes, RBAC | Build it yourself |
| License | MIT | MIT (Claude Code itself is proprietary) |

## Honesty flags

- **No default model** is documented — always pass `model=`.
- **No single full `create_deep_agent` signature** is published; the kwarg list above is assembled from multiple pages/sources.
- The README lists **capabilities**, not built-in tool names; the tool-name table is from the Tools doc.
- `0.6.8` removed public exports `SubagentRunStream`, `AsyncSubagentRunStream`, `SubagentTransformer`. No `instructions`→`system_prompt` rename was ever documented — the docs just use `system_prompt`.
