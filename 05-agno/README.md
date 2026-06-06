# 05 · Agno

Agno is an **"Agent OS"** — an SDK + runtime (AgentOS) that treats an agent like a process with
its own model, tools, and three persistence layers:

| Layer | How | Shown here |
|-------|-----|-----------|
| **Storage** (sessions) | `db=SqliteDb(...)` + `add_history_to_context` | ✅ SQLite |
| **Memory** (user facts) | `enable_user_memories=True` / `MemoryManager` | ✅ |
| **Knowledge** (RAG) | `knowledge=...` | — (concept only) |

`agent.py` builds an agent with a custom tool + SQLite session storage + user memory, then runs
it twice in one session to show it remembers.

## Run
```bash
pip install -r requirements.txt          # agno + sqlalchemy (for SqliteDb)
python agent.py                          # needs OPENAI_API_KEY
```

## Notice
- Model-agnostic: swap `OpenAIChat(id="gpt-4o-mini")` for `from agno.models.google import Gemini`.
- The runtime is `AgentOS` (`from agno.os import AgentOS`) — it serves agents as an API with
  sessions / RBAC; here we use the `Agent` directly.
- Session history persists to `tmp/agno.db` (SQLite) — inspect it to see the "OS" state.

**Verified:** ✅ Turn 2 called `get_weather(city=Bengaluru)`, recalling Turn 1 from session storage.
