# 04 · Deep Agents

LangChain's **batteries-included agent harness** — and the climax of the workshop.
Every framework demo shares one use case (a research assistant on live web search
via Tavily); Deep Agents is where it goes *deep*. You bring a model, tools, and a
system prompt; deepagents auto-composes planning, a virtual filesystem, subagents,
summarization, long-term memory, and skills as a middleware stack.

This demo (`agent.py`, `gpt-4o-mini`) puts the signature capabilities on display
at once:

| Capability | What you'll see | deepagents API used |
|---|---|---|
| **Planning** | a `write_todos` plan up front | `TodoListMiddleware` (auto) |
| **Subagents** | a `researcher` digs each subtopic in its own context via the `task` tool | `subagents=[researcher]` → `SubAgentMiddleware` |
| **Live web search** | Tavily `web_search`, cited in the report | custom `tools=[web_search]` |
| **Virtual filesystem** | `write_file("report.md")` lands a **real** `report.md` on disk | `backend=FilesystemBackend(root_dir=HERE, virtual_mode=True)` |
| **Long-term memory** | a later session (different `thread_id`) **recalls** the user's prefs/topics | `store=InMemoryStore()` + `CompositeBackend{"/memories/" → StoreBackend}` |
| **Middleware** | the always-on memory channel injects saved prefs into every prompt | `memory=["/memories/preferences.md"]` → `MemoryMiddleware` |
| **Skills** | a progressively-disclosed `concise-summary` skill | `skills=["skills/"]` → `SkillsMiddleware` |
| **Context Hub + versioning** | *(optional)* persist files to a commit-versioned LangSmith Hub repo | `USE_CONTEXT_HUB=1` → `ContextHubBackend` |

### Project layout (convention-based)
```
04-deepagents/
├── agent.py                       # create_deep_agent(...) — exported as `agent`
├── AGENTS.md                      # system prompt (+ memory guidance)
├── deepagents.toml                # deploy config: [agent] name + model
├── langgraph.json                 # graph id "deep_agent" -> ./agent.py:agent
└── skills/concise-summary/SKILL.md
```

## Run
```bash
pip install -r requirements.txt          # repo-root requirements
cd 04-deepagents
../.venv/bin/python agent.py             # needs OPENAI_API_KEY + TAVILY_API_KEY (repo-root .env)
```
`agent.py` runs the full flow twice to prove **cross-session memory**:
- **Run 1** (`thread_id="session-1"`): plan → `researcher` subagent → `web_search`
  → write `report.md` on disk → summary (honoring the saved ≤5-bullet preference).
- **Run 2** (`thread_id="session-2"`, a brand-new conversation sharing only the
  `store`): asked "what do you already know about me?" — it answers **from memory,
  without searching**, recalling the user's name, summary preference, and past
  research topics.

### Example prompt
> Research the current state of AI agent frameworks — compare LangGraph, Google
> ADK, and Agno — and save a structured report to `report.md`. Follow any saved
> preferences you have about how I like summaries.

## How memory works here
- A **`CompositeBackend`** routes file paths by prefix: `"/memories/…"` → a
  **`StoreBackend`** backed by a LangGraph **`Store`** (durable, **cross-thread**);
  everything else → the on-disk `FilesystemBackend` (so `report.md` stays a real
  file). Memory written in one thread is visible from any other thread sharing the
  `store`.
- We use **`InMemoryStore`** (in-process) — enough to demonstrate recall across two
  `thread_id`s in one run. For durability across **process restarts**, swap in a
  DB-backed `BaseStore` (e.g. `langgraph.store.postgres.PostgresStore`) — *no other
  code changes*. That's the `BaseStore` abstraction.
- The agent persists/updates memory itself via `write_file`/`edit_file` to
  `/memories/preferences.md` (see AGENTS.md). The demo seeds that file once so the
  very first run already has something to recall.

## The middleware stack (auto-composed by `create_deep_agent`)
You don't hand-list middleware — passing `subagents=`, `skills=`, `memory=`, and a
`backend=` lights up the right rows. Order (verified against deepagents 0.6.8
`graph.py`):

```
TodoListMiddleware → SkillsMiddleware → FilesystemMiddleware → SubAgentMiddleware
  → SummarizationMiddleware → PatchToolCallsMiddleware
  → [your middleware=…]
  → AnthropicPromptCachingMiddleware → MemoryMiddleware → HumanInTheLoopMiddleware
```
`HumanInTheLoopMiddleware` appears only if you pass `interrupt_on=` / interrupt
permissions. A read-only research agent doesn't need it; it shines when an agent
takes a consequential action (the `interrupt_on={"write_file": True}` line in
`agent.py` is commented as the hook).

## Optional: Context Hub + versioning
```bash
USE_CONTEXT_HUB=1 ../.venv/bin/python agent.py    # needs LANGSMITH_API_KEY
```
Routes the agent's files to a **LangSmith Hub agent repo** where **every write is a
commit** → full version history of `report.md`, diffable/rollback-able in LangSmith.

**Tested live (free tier, this account):** a push *does* create a persistent,
commit-hash-versioned repo — confirmed by pulling it back in a fresh client
(content + a 64-char commit hash). One caveat in deepagents 0.6.8:
`ContextHubBackend` extracts the commit hash from the push URL with a regex
expecting a trailing `:<hash>`, but LangSmith now returns `.../<repo>/<hash>?query`,
so the backend doesn't echo the hash locally — **cosmetic only; storage and
versioning still work server-side.** It's left **off by default** so the live demo
never depends on the network or this parsing quirk.

## Deploy
`deepagents-cli` reads `deepagents.toml` + `AGENTS.md`:
```bash
uv tool install deepagents-cli && deepagents deploy
```

**Verified:** ✅ plan → `researcher`/`web_search` → `report.md` on disk → **memory
recall across two threads**, on `gpt-4o-mini`. Context Hub verified working
(versioned) but kept opt-in.
