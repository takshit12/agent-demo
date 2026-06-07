"""Google ADK agent on LangSmith — the ADK research agent wrapped as a LangGraph graph.

ADK doesn't deploy to LangSmith natively. We wrap an ADK `Runner` with
`saf_sdk.adk.wrap(...)` + `LangsmithSessionService()` so it becomes a LangGraph graph that
`langgraph dev` / `langgraph deploy` can serve — and its session state persists through
LangSmith. Pattern: github.com/langchain-samples/adk-deployment-demo

Run:
    langgraph dev                       # local Agent Server + Studio (interactive, in the browser)
    langgraph deploy --name adk-demo    # deploy to LangSmith Deployment

Needs GOOGLE_API_KEY (or GEMINI_API_KEY) + LANGSMITH_API_KEY + TAVILY_API_KEY in the repo-root .env.
"""

from __future__ import annotations

import os

from dotenv import load_dotenv

load_dotenv()

# google-adk / google-genai read GEMINI_API_KEY; mirror GOOGLE_API_KEY into it.
if os.getenv("GOOGLE_API_KEY") and not os.getenv("GEMINI_API_KEY"):
    os.environ["GEMINI_API_KEY"] = os.environ["GOOGLE_API_KEY"]

from google.adk.agents import LlmAgent
from google.adk.runners import Runner
from saf_sdk.adk import LangsmithSessionService, wrap
from tavily import TavilyClient

_tavily = TavilyClient()  # reads TAVILY_API_KEY from the environment


def web_search(query: str) -> str:
    """Search the web for current information and return the top results.

    Args:
        query: A natural-language search query.

    Returns:
        A synthesized answer followed by the top source snippets.
    """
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


research_agent = LlmAgent(
    model="gemini-flash-latest",
    name="research_agent",
    description="A research assistant that answers questions using live web search.",
    instruction=(
        "You are a research assistant. For any question that needs current or "
        "factual information, call the web_search tool, then answer concisely and "
        "cite the sources you used."
    ),
    tools=[web_search],
)

# Wrap the ADK Runner as a LangGraph graph. LangsmithSessionService persists the ADK
# session state through LangSmith's checkpointer, so threads are durable.
agent = wrap(
    Runner(
        agent=research_agent,
        app_name="adk_research_agent",
        session_service=LangsmithSessionService(),
    )
)
