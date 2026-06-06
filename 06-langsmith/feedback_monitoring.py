"""LangSmith — monitoring + human feedback (Workshop Segment 6C).

Tag/metadata an invocation, filter runs, attach human feedback, and skip tracing.

Run:
    python feedback_monitoring.py    # needs OPENAI_API_KEY + LANGSMITH_API_KEY
"""

from __future__ import annotations

import os

from dotenv import load_dotenv

load_dotenv()
os.environ.setdefault("LANGSMITH_TRACING", "true")
PROJECT = os.environ.setdefault("LANGSMITH_PROJECT", "agents-workshop")

from langchain_core.messages import HumanMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from langsmith import Client, tracing_context


@tool
def get_weather(city: str) -> str:
    """Get the current weather for a given city (mock)."""
    return f"{city}: 28C, light clouds"


agent = create_react_agent(model=ChatOpenAI(model="gpt-4o-mini", temperature=0), tools=[get_weather])
client = Client()


if __name__ == "__main__":
    # 1) tags + metadata on an invocation
    agent.invoke(
        {"messages": [HumanMessage("Weather in London?")]},
        config={"tags": ["workshop", "demo-run"], "metadata": {"user_id": "alice", "session": "june-2026"}},
    )

    # 2) filter runs programmatically
    runs = list(client.list_runs(project_name=PROJECT, filter='has(tags, "workshop")'))
    print(f"runs tagged 'workshop': {len(runs)}")

    # 3) attach human feedback to the most recent run
    recent = list(client.list_runs(project_name=PROJECT, limit=1))
    if recent:
        client.create_feedback(run_id=recent[0].id, key="thumbs_up", score=1, comment="Great answer")
        print("feedback attached to run:", recent[0].id)

    # 4) skip tracing for a block (e.g. test/eval runs)
    with tracing_context(enabled=False):
        agent.invoke({"messages": [HumanMessage("This call is NOT traced.")]})
    print("done — open project", PROJECT, "in LangSmith")
