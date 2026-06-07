# Deep Agents — the deep-research agent (verified notes)

The whole workshop demos ONE use case — a **research assistant** powered by live
web search (a real Tavily `web_search` tool). Deep Agents is the climax: the same
research task taken *deep*, with the framework's signature capabilities all on at
once. This file documents the deep-research agent (`04-deepagents/agent.py`, graph
id **`deep_agent`**) and the deployable layout it follows.

Sources: [overview](https://docs.langchain.com/oss/python/deepagents/overview) ·
[long-term-memory](https://docs.langchain.com/oss/python/deepagents/long-term-memory) ·
[memory](https://docs.langchain.com/oss/python/deepagents/memory) ·
[context-engineering](https://docs.langchain.com/oss/python/deepagents/context-engineering) ·
[github.com/langchain-ai/deepagents](https://github.com/langchain-ai/deepagents) · PyPI.
APIs re-verified against deepagents docs via context7 on 2026-06-07.

## What "one step further" means here

The base agent searches the web and answers. The deep-research agent adds, in one
`create_deep_agent(...)` call:

1. **Planning** — the agent writes a todo list with `write_todos`, breaking the
   topic into 3-5 subtopics + a write step + a summarize step.
2. **Subagents** — it delegates each subtopic to a focused `researcher` subagent
   (its own context window) via the built-in `task` tool; the subagent runs
   `web_search` and returns tight, source-cited findings.
3. **Virtual filesystem** — it writes a structured **`report.md`** with `write_file`;
   backed by a `FilesystemBackend`, that lands as a REAL file on disk.
4. **Long-term memory across sessions** — durable notes under `/memories/` persist
   in a LangGraph Store, so a LATER session (a different `thread_id`) recalls the
   user's stated preferences and past research topics. Persona for the demo: **Alice**.
5. **The auto middleware stack** — `create_deep_agent` composes the standard
   deepagents middleware so you don't hand-list it.
6. **Skills** — a progressively-disclosed `concise-summary` skill (the house style
   for the final recap).
7. **Context Hub** — OPTIONAL, env-gated (`USE_CONTEXT_HUB`): persist files to a
   commit-hash-VERSIONED LangSmith Hub agent repo.

## The single custom tool (verbatim shape)

```python
from tavily import TavilyClient
_tavily = TavilyClient()  # reads TAVILY_API_KEY

def web_search(query: str) -> str:
    """Search the web for current information about a query and return the top results."""
    resp = _tavily.search(query, max_results=3, include_answer=True)
    ...  # answer + titled, URL-cited bullets
```

Plain typed, docstring-ed function → deepagents infers the schema from the
signature + docstring (same convention as `@tool`). The main agent orchestrates;
the `researcher` subagent does the per-subtopic digging.

## Subagent (the `task` tool)

A subagent is a plain dict; passing `subagents=[...]` lights up `SubAgentMiddleware`
and exposes the `task` tool. Schema confirmed against deepagents 0.6.8
(`deepagents.middleware.subagents.SubAgent`): required `name`/`description`/`system_prompt`,
optional `tools`.

```python
researcher = {
    "name": "researcher",
    "description": "Researches a single subtopic with web_search; returns source-cited findings.",
    "system_prompt": "You are a focused research assistant. You are given ONE subtopic. ...",
    "tools": [web_search],
}
```

## Long-term memory + filesystem (the `CompositeBackend`)

A single `CompositeBackend` routes file paths to two stores by prefix — confirmed
against the deepagents long-term-memory docs (context7):

```python
from deepagents.backends import CompositeBackend, FilesystemBackend, StoreBackend
from langgraph.store.memory import InMemoryStore

memory_store = InMemoryStore()
MEMORY_NAMESPACE = ("research_assistant", "memories")

backend = CompositeBackend(
    default=FilesystemBackend(root_dir=HERE, virtual_mode=True),   # report.md → real file on disk
    routes={"/memories/": StoreBackend(store=memory_store,
                                       namespace=lambda rt: MEMORY_NAMESPACE)},  # durable, cross-thread
)
```

- `"/memories/..."` → `StoreBackend` → persists to the LangGraph `Store` (cross-thread,
  survives the conversation: the long-term-memory channel).
- everything else → `FilesystemBackend` rooted at the demo folder, `virtual_mode=True`
  → `write_file("report.md")` lands a real `report.md`, while path traversal is blocked.

Per-user scoping in production: `namespace=lambda rt: (rt.server_info.user.identity,)`
(verbatim from the deepagents memory docs). `InMemoryStore` is process-local — enough
to demonstrate cross-thread recall (two `thread_id`s sharing one `store`); swap a
DB-backed `BaseStore` (e.g. `PostgresStore`) for true cross-process durability, same
interface.

## Memory wires: `memory=` + `store=` + `MemoryMiddleware`

```python
agent = create_deep_agent(
    model="openai:gpt-4o-mini",
    system_prompt=Path("AGENTS.md").read_text(),
    tools=[web_search],
    subagents=[researcher],          # → SubAgentMiddleware (the `task` tool)
    skills=["skills/"],              # → SkillsMiddleware (progressive disclosure)
    memory=["/memories/preferences.md"],  # → MemoryMiddleware (always-on memory channel)
    backend=backend,                 # → FilesystemMiddleware (report.md + /memories/)
    store=memory_store,              # → durable cross-thread Store
)
```

- `store=` is the StoreBackend's durable, cross-thread home.
- `memory=["/memories/preferences.md"]` makes `MemoryMiddleware` load that file from
  the backend every run and inject it into the system prompt — the always-on "what I
  know about this user" channel. On the FIRST run the file may not exist yet (the
  middleware silently skips it); once the agent saves it via `write_file`/`edit_file`,
  every LATER run on any thread sees the preferences up front. (context7,
  long-term-memory docs: *"When users tell you their preferences, save them to
  `/memories/...` so you remember them in future conversations."*)

## The auto middleware stack (deepagents 0.6.8, `create_deep_agent`)

`create_deep_agent` auto-builds the stack; the two toggles `memory=` and `skills=`
light up the memory/skills rows. Order, top → bottom:

```
TodoListMiddleware            ← the write_todos planning tool
SkillsMiddleware              ← present because skills= is passed
FilesystemMiddleware          ← ls/read/write/edit/glob/grep + backend
SubAgentMiddleware            ← the task tool (present: subagents=)
SummarizationMiddleware       ← auto-summarizes history near the limit
PatchToolCallsMiddleware      ← repairs malformed tool calls
── your middleware=[...] is inserted here ──
AnthropicPromptCachingMiddleware  (no-ops for non-Anthropic models)
MemoryMiddleware              ← present because memory= is passed
HumanInTheLoopMiddleware      ← only if interrupt_on=/permissions set
```

## Skills (progressive disclosure)

A skill is a directory with a `SKILL.md` (YAML frontmatter `name` + `description`,
then instructions). deepagents loads it via progressive disclosure: only the
name+description sit in the prompt; the agent pulls the full instructions on demand.
The demo ships `04-deepagents/skills/concise-summary/SKILL.md` — the house style for
the final research recap (lead line → ≤5 bullets → one next step).

## Context Hub + versioning (optional, env-gated)

`USE_CONTEXT_HUB=1` swaps the backend for a `ContextHubBackend("-/deepagents-research")`,
persisting files to a LangSmith **Hub agent repo**. Every write is a COMMIT, so the
repo is commit-hash VERSIONED — full history of `report.md`, diffable/rollback-able in
LangSmith. Requires `LANGSMITH_API_KEY`. Off by default so the live demo never depends
on the network. (Live-verified caveat in 0.6.8: the backend parses the commit hash from
the push URL with a regex expecting a `:<hash>` suffix, but LangSmith now returns
`.../<repo>/<hash>?query`, so the hash isn't echoed locally even though the commit lands
server-side — cosmetic only; storage + versioning work.)

## Deployable layout (the convention)

```
04-deepagents/
├── agent.py          # create_deep_agent(...)  → graph id "deep_agent"
├── AGENTS.md         # system prompt / identity (the deep-research workflow)
├── deepagents.toml   # deploy manifest
├── langgraph.json    # { "graphs": { "deep_agent": "./agent.py:agent" } }
└── skills/
    └── concise-summary/
        └── SKILL.md
```

`deepagents.toml` (verified schema — an `[agent]` table with a name and a
`provider:model` string):

```toml
[agent]
name = "research-agent"
model = "openai:gpt-4o-mini"
```

Deploy: `uv tool install deepagents-cli` then `deepagents deploy` (reads
`deepagents.toml` + `AGENTS.md`). Keys used: `OPENAI_API_KEY`, `TAVILY_API_KEY`,
`LANGSMITH_API_KEY` (the latter only for the optional Context Hub branch).

## Honesty flags

- **No default model** is documented — always pass `model=`.
- The `MemoryMiddleware` skips a `memory=` file that doesn't exist yet (first run);
  it shows up once the agent (or a seed step) writes it.
- `InMemoryStore` is process-local; cross-thread recall is real within one run of the
  script (shared `store`), but for cross-process durability swap a DB-backed `BaseStore`.
- The Context Hub branch is opt-in; the default path stays on local disk on purpose.
