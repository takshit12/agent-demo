"""LangSmith — monitoring + human feedback for the research assistant (Workshop Segment 6C).

The shared workshop use case: a research assistant powered by live web search (Tavily).
Tag/metadata a research invocation, filter runs, attach human feedback, and skip tracing.

Run:
    python feedback_monitoring.py    # needs OPENAI_API_KEY + LANGSMITH_API_KEY + TAVILY_API_KEY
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
from langchain.agents import create_agent
from langsmith import Client, tracing_context
from tavily import TavilyClient

_tavily = TavilyClient()  # reads TAVILY_API_KEY from the environment


@tool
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


agent = create_agent(
    model=ChatOpenAI(model="gpt-4o-mini", temperature=0),
    tools=[web_search],
    system_prompt=(
        "You are a research assistant. Use the web_search tool to find current, "
        "factual information, then answer concisely and cite your sources."
    ),
)
client = Client()


if __name__ == "__main__":
    # 1) tags + metadata on a research invocation
    agent.invoke(
        {"messages": [HumanMessage("What are the latest open-source LLMs in 2026?")]},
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
