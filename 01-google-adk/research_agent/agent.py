"""Google ADK — minimal research agent (Workshop Segment 2, Layer B).

Run it two ways:
    python 01-google-adk/research_agent/agent.py   # one-shot script (Runner + run_async)
    adk web 01-google-adk                          # browser UI -> pick the `research_agent` app

Needs GOOGLE_API_KEY (or GEMINI_API_KEY) + TAVILY_API_KEY in the environment.

APIs verified against https://adk.dev/agents/ and
https://adk.dev/tools-custom/function-tools/ (June 2026).
"""

from __future__ import annotations

import asyncio
import os

from dotenv import load_dotenv

load_dotenv()  # read GOOGLE_API_KEY / GEMINI_API_KEY from the repo-root .env

from google.adk import Workflow  # ADK 2.x graph engine (replaces the deprecated SequentialAgent)
from google.adk.agents import LlmAgent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from tavily import TavilyClient

GOOGLE_MODEL = "gemini-flash-latest"

# google-adk / google-genai read GEMINI_API_KEY; mirror GOOGLE_API_KEY into it.
if os.getenv("GOOGLE_API_KEY") and not os.getenv("GEMINI_API_KEY"):
    os.environ["GEMINI_API_KEY"] = os.environ["GOOGLE_API_KEY"]

_tavily = TavilyClient()  # reads TAVILY_API_KEY from the environment


# --- A custom tool is just a typed, docstring-ed Python function. ---
# ADK auto-wraps a native function into a FunctionTool when you put it in tools=[...].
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


# --- Single LlmAgent with one tool (exported as root_agent for `adk run`). ---
root_agent = LlmAgent(
    model=GOOGLE_MODEL,
    name="research_agent",
    description="A research assistant that answers questions using live web search.",
    instruction=(
        "You are a research assistant. For any question that needs current or "
        "factual information, call the web_search tool, then answer concisely and "
        "cite the sources you used."
    ),
    tools=[web_search],  # native function -> auto-wrapped FunctionTool
)


# --- Optional: a Workflow pipeline (researcher -> summarizer). ---
# ADK 2.x replaced SequentialAgent with the graph-based Workflow. A 3+ element
# edge tuple ("START", a, b) wires an unconditional sequential chain.
researcher = LlmAgent(
    model=GOOGLE_MODEL,
    name="researcher",
    description="Gathers raw web findings for a topic.",
    instruction="Call web_search for the user's topic and output the raw findings as a bullet list.",
    tools=[web_search],
)
summarizer = LlmAgent(
    model=GOOGLE_MODEL,
    name="summarizer",
    description="Writes a tight summary of the gathered findings.",
    instruction="Read the prior findings in the conversation and write a one-paragraph executive summary.",
)
research_pipeline = Workflow(
    name="research_pipeline",
    description="Researches a topic, then summarizes it.",
    edges=[("START", researcher, summarizer)],
)


APP_NAME, USER_ID, SESSION_ID = "workshop", "attendee", "s1"


async def ask(agent, query: str) -> str:
    """Run one query through an agent via Runner + run_async; print the final reply."""
    session_service = InMemorySessionService()
    await session_service.create_session(
        app_name=APP_NAME, user_id=USER_ID, session_id=SESSION_ID
    )
    runner = Runner(agent=agent, app_name=APP_NAME, session_service=session_service)
    content = types.Content(role="user", parts=[types.Part(text=query)])
    final = ""
    async for event in runner.run_async(
        user_id=USER_ID, session_id=SESSION_ID, new_message=content
    ):
        if event.is_final_response() and event.content and event.content.parts:
            final = event.content.parts[0].text.strip()
    print(f"USER : {query}\nAGENT: {final}\n")
    return final


async def main() -> None:
    print("== Single LlmAgent ==")
    await ask(root_agent, "What are the most popular AI agent frameworks in 2026?")
    print("== Workflow pipeline ==")
    await ask(research_pipeline, "Summarize the latest in open-source LLMs for my engineering team.")


if __name__ == "__main__":
    asyncio.run(main())
