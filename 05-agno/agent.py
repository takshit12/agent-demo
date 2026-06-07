"""Agno — a minimal "Agent OS" agent (Workshop Segment 5).

Agno frames an agent like a process in an operating system: it owns a model, tools,
and three persistence layers —
  - Storage   (db=)                     session chat history   -> SqliteDb here
  - Memory    (enable_user_memories=)   cross-session user facts
  - Knowledge (knowledge=)              RAG over documents     (not shown here)

We build a research assistant: live web search (Tavily) + SQLite session storage + user
memory, then run it twice in one session to show it both searches AND remembers the user.

Run:
    python agent.py        # needs OPENAI_API_KEY and TAVILY_API_KEY
Agno is model-agnostic — swap OpenAIChat for `from agno.models.google import Gemini`.
"""

from __future__ import annotations

from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

from tavily import TavilyClient

from agno.agent import Agent
from agno.db.sqlite import SqliteDb
from agno.models.openai import OpenAIChat

DB_PATH = Path(__file__).parent / "tmp" / "agno.db"
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

_tavily = TavilyClient()  # reads TAVILY_API_KEY from the environment (after load_dotenv())


def web_search(query: str) -> str:
    """Search the web for current information about a query and return the top results."""
    try:
        resp = _tavily.search(query, max_results=3, include_answer=True)
        lines = []
        if resp.get("answer"):
            lines.append(resp["answer"])
        for r in resp.get("results", []):
            lines.append(f"- {r['title']}: {r['content'][:200].strip()} ({r['url']})")
        return "\n".join(lines) if lines else "No results found."
    except Exception as e:
        return f"(web search unavailable: {type(e).__name__})"


agent = Agent(
    name="research-agent",
    model=OpenAIChat(id="gpt-4o-mini"),
    db=SqliteDb(db_file=str(DB_PATH)),   # Storage: session history persisted to SQLite
    # Idiomatic Agno alt: `from agno.tools.tavily import TavilyTools` -> tools=[TavilyTools()].
    tools=[web_search],                  # we use the shared plain function for cross-demo consistency
    enable_user_memories=True,           # Memory: cross-session user facts (preferences, interests)
    add_history_to_context=True,         # feed prior turns back into context
    instructions=(
        "You are a research assistant. Use the web_search tool whenever a question needs "
        "current, factual, or up-to-date information, and cite the source URLs you used. "
        "Remember the user's stated preferences — their topics of interest and preferred "
        "answer format/length — and tailor every future answer to them (e.g. if they asked "
        "for short, bulleted answers, keep using short bullets across sessions)."
    ),
    markdown=True,
)


if __name__ == "__main__":
    uid, sid = "alice", "demo-session"
    print("\n=== Turn 1 (state a preference + research a topic) ===")
    agent.print_response(
        "Hi, I'm Alice. I'm researching AI agent frameworks and I prefer short, bulleted "
        "answers. Look up what Agno is and give me the gist.",
        user_id=uid,
        session_id=sid,
    )
    print("\n=== Turn 2 (web search + remembered preference/topic) ===")
    agent.print_response(
        "What's the latest on the topic I'm researching?",
        user_id=uid,
        session_id=sid,
    )
    print(
        "\nNote: user memories + session history live in SqliteDb (tmp/agno.db), so "
        "re-running this script in a NEW process still remembers Alice — that Alice "
        "researches AI agent frameworks and prefers short, bulleted answers (durable "
        "across sessions)."
    )
