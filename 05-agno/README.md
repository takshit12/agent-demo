# 05 · Agno

Agno is an **"Agent OS"** — an SDK + runtime (AgentOS) that treats an agent like a process with
its own model, tools, and three persistence layers:

| Layer | How | Shown here |
|-------|-----|-----------|
| **Storage** (sessions) | `db=SqliteDb(...)` + `add_history_to_context` | ✅ SQLite |
| **Memory** (user facts) | `enable_user_memories=True` / `MemoryManager` | ✅ |
| **Knowledge** (RAG) | `knowledge=...` | — (concept only) |

**The shared use case:** a research assistant powered by live web search (Tavily).
**Agno's step further:** **durable, cross-session personalization** — `SqliteDb` + user memories
mean the agent remembers *who you are* and *how you like answers* across separate runs (even a
brand-new process).

`agent.py` builds the research agent with the `web_search` tool + SQLite session storage + user
memory, then runs it twice in one session to show it both **searches the web** and **remembers the
user's stated preference**.

## Run
```bash
pip install -r requirements.txt          # agno + sqlalchemy (for SqliteDb)
python agent.py                          # needs OPENAI_API_KEY + TAVILY_API_KEY
```
**Example prompt:** *"Hi, I'm Alice, I prefer short bulleted answers — look up what Agno is."*
then (same or a new run) *"What's the latest on the topic I'm researching?"* — it recalls Alice's
topic and format.

## Notice
- Model-agnostic: swap `OpenAIChat(id="gpt-4o-mini")` for `from agno.models.google import Gemini`.
- The runtime is `AgentOS` (`from agno.os import AgentOS`) — it serves agents as an API with
  sessions / RBAC; here we use the `Agent` directly.
- Session history persists to `tmp/agno.db` (SQLite) — inspect it to see the "OS" state.

**Verified:** ✅ Turn 2 called `web_search` *and* tailored its answer using the preference Alice
stated in Turn 1 — durable in `tmp/agno.db`, so a fresh process still remembers her.
