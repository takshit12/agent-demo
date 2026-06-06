"""Agno — a minimal "Agent OS" agent (Workshop Segment 5).

Agno frames an agent like a process in an operating system: it owns a model, tools,
and three persistence layers —
  - Storage   (db=)                     session chat history   -> SqliteDb here
  - Memory    (enable_user_memories=)   cross-session user facts
  - Knowledge (knowledge=)              RAG over documents     (not shown here)

We build a runnable agent with a custom tool + SQLite session storage + user memory,
then run it twice in the same session to show it remembers.

Run:
    python agent.py        # needs OPENAI_API_KEY
Agno is model-agnostic — swap OpenAIChat for `from agno.models.google import Gemini`.
"""

from __future__ import annotations

from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

from agno.agent import Agent
from agno.db.sqlite import SqliteDb
from agno.models.openai import OpenAIChat

DB_PATH = Path(__file__).parent / "tmp" / "agno.db"
DB_PATH.parent.mkdir(parents=True, exist_ok=True)


def get_weather(city: str) -> str:
    """Return the current weather for a city (mock)."""
    table = {"bengaluru": "28C, light clouds", "london": "14C, drizzle"}
    return table.get(city.lower(), f"{city}: 25C, clear (mock).")


agent = Agent(
    name="workshop-agent",
    model=OpenAIChat(id="gpt-4o-mini"),
    db=SqliteDb(db_file=str(DB_PATH)),   # Storage: session history persisted to SQLite
    tools=[get_weather],                 # a plain Python function as a tool
    enable_user_memories=True,           # Memory: cross-session user facts
    add_history_to_context=True,         # feed prior turns back into context
    instructions="You are a concise assistant. Use get_weather for weather questions.",
    markdown=True,
)


if __name__ == "__main__":
    uid, sid = "alice", "demo-session"
    print("\n=== Turn 1 ===")
    agent.print_response("Hi, I'm Alice and I live in Bengaluru.", user_id=uid, session_id=sid)
    print("\n=== Turn 2 (same session — should remember Bengaluru) ===")
    agent.print_response("What's the weather where I live?", user_id=uid, session_id=sid)
