# 05 · Agno — teaching script

**Folder:** `05-agno/` · **Run:** `python 05-agno/agent.py` · **Needs:** `OPENAI_API_KEY`

▶ **Say (open):** "Agno's pitch is 'Agent OS' — and in practice it's the **fastest to stand up**.
Watch: in one constructor I get a tool-using agent that *also* has session storage and
cross-session user memory already wired in. No extra plumbing."

---

## The code, walked

### A tool — a function, again
```python
def get_weather(city: str) -> str:
    """Return the current weather for a city (mock)."""
    ...
```
- Plain function, passed straight to `tools=[...]`. (Phase 1, fourth framework, same idea.)

### The whole agent — batteries in the constructor
```python
agent = Agent(
    name="workshop-agent",
    model=OpenAIChat(id="gpt-4o-mini"),
    db=SqliteDb(db_file="tmp/agno.db"),   # Storage: session history -> SQLite
    tools=[get_weather],
    enable_user_memories=True,            # Memory: cross-session user facts
    add_history_to_context=True,          # feed prior turns back in
    instructions="You are a concise assistant. Use get_weather for weather questions.",
    markdown=True,
)
```
Walk it — this is the whole point of the segment:
- `model=OpenAIChat(id="gpt-4o-mini")` — and it's **model-agnostic**: swap one line for
  `from agno.models.google import Gemini` and you're on Gemini.
- `db=SqliteDb(...)` — **Storage layer**: the session's chat history, persisted to a real SQLite
  file. (SQLite for dev, Postgres for prod — same parameter.)
- `enable_user_memories=True` — **Memory layer**: Agno extracts and stores durable facts about
  the user across sessions.
- That's Agno's three-layer model — **Sessions, User Memories, Knowledge** — and two of the three
  are *just keyword arguments here.*

▶ **Say:** "Compare the effort. In LangGraph, memory was a checkpointer object plus a thread id.
Here it's `db=...` and `enable_user_memories=True` in the constructor. That's why Agno wins on
time-to-first-running-agent-with-memory."

### Running it
```python
agent.print_response("Hi, I'm Alice and I live in Bengaluru.", user_id="alice", session_id="demo-session")
agent.print_response("What's the weather where I live?",        user_id="alice", session_id="demo-session")
```
- `print_response` runs the loop and pretty-prints it. Same `user_id`/`session_id` → it remembers.

---

## Run it
```bash
python 05-agno/agent.py
```

## What you'll see (verified)
```
=== Turn 1 ===
┃ Hi Alice! It's nice to meet you. How can I assist you today? ┃

=== Turn 2 (same session — should remember Bengaluru) ===
┏━ Tool Calls ━
┃ • get_weather(city=Bengaluru) ┃
┏━ Response ━
┃ The current weather in Bengaluru is 28°C with light clouds... ┃
```
▶ **Say after:** "Turn 2 is the moment. We asked 'weather where I live' — Agno pulled **Bengaluru**
from the session it stored in SQLite, then called the tool with it. Two memory layers and a tool
loop, and we wrote one constructor. There's even a `tmp/agno.db` file on disk now — that's the
'OS' state you can inspect."

### And the runtime
▶ **Say:** "The 'OS' in Agent OS is real: `from agno.os import AgentOS` wraps this same agent in a
served API — sessions, memory, audit logs — that you deploy on any container host. Same agent,
now a service."

---

## Test / exercise
- Re-run the script **twice**. Because the DB persists, the second run already "knows" Alice
  before turn 1 — the memory survived the process exiting.
- Swap `OpenAIChat` for `agno.models.google.Gemini` (and use `GOOGLE_API_KEY`) — same agent, new
  provider, one line.

▶ **Say (transition):** "We've now built agents five ways. Every one of them was invisible while
it ran. The final segment makes them *observable* — and that's LangSmith."
