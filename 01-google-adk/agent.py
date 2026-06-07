"""Google ADK — minimal news agent (Workshop Segment 2, Layer B).

Run it two ways:
    python agent.py                  # one-shot, via Runner + run_async (this file)
    adk run examples/adk_news_agent  # ADK CLI (uses the exported root_agent)

Needs GOOGLE_API_KEY (or GEMINI_API_KEY) in the environment.

APIs verified against https://adk.dev/agents/ and
https://adk.dev/tools-custom/function-tools/ (June 2026).
"""

from __future__ import annotations

import asyncio
import os

from dotenv import load_dotenv

load_dotenv()  # read GOOGLE_API_KEY / GEMINI_API_KEY from the repo-root .env

from google.adk.agents import LlmAgent
# Note: SequentialAgent is deprecated in ADK 2.x (-> graph-based `Workflow`) but still works.
from google.adk.agents.sequential_agent import SequentialAgent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

GOOGLE_MODEL = "gemini-flash-latest"

# google-adk / google-genai read GEMINI_API_KEY; mirror GOOGLE_API_KEY into it.
if os.getenv("GOOGLE_API_KEY") and not os.getenv("GEMINI_API_KEY"):
    os.environ["GEMINI_API_KEY"] = os.environ["GOOGLE_API_KEY"]


# --- A custom tool is just a typed, docstring-ed Python function. ---
# ADK auto-wraps a native function into a FunctionTool when you put it in tools=[...].
def search_news(topic: str) -> dict:
    """Return mock news headlines for a given topic.

    Args:
        topic: The subject to fetch headlines about.

    Returns:
        A dict with the topic and a list of mock headlines.
    """
    mock = {
        "ai": [
            "Open models close the gap on frontier labs",
            "Regulators publish first agent-safety guidelines",
            "On-device agents ship in mainstream phones",
        ],
        "space": [
            "Reusable lander completes third lunar trip",
            "New telescope spots water on a rocky exoplanet",
        ],
    }
    headlines = mock.get(topic.lower(), [f"No headlines cached for '{topic}'."])
    return {"topic": topic, "headlines": headlines}


# --- Single LlmAgent with one tool (exported as root_agent for `adk run`). ---
root_agent = LlmAgent(
    model=GOOGLE_MODEL,
    name="news_agent",
    description="Answers questions about current news for a topic.",
    instruction=(
        "You are a news assistant. When the user asks about a topic, call the "
        "search_news tool and summarize the headlines in 2-3 sentences."
    ),
    tools=[search_news],  # native function -> auto-wrapped FunctionTool
)


# --- Optional: a SequentialAgent pipeline (researcher -> summarizer). ---
researcher = LlmAgent(
    model=GOOGLE_MODEL,
    name="researcher",
    description="Gathers raw headlines for a topic.",
    instruction="Call search_news for the user's topic and output the raw headlines as a bullet list.",
    tools=[search_news],
)
summarizer = LlmAgent(
    model=GOOGLE_MODEL,
    name="summarizer",
    description="Writes a tight summary of gathered headlines.",
    instruction="Read the prior headlines in the conversation and write a one-paragraph executive summary.",
)
news_pipeline = SequentialAgent(
    name="news_pipeline",
    sub_agents=[researcher, summarizer],
    description="Researches a topic, then summarizes it.",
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
    await ask(root_agent, "What's the latest in AI?")
    print("== SequentialAgent pipeline ==")
    await ask(news_pipeline, "Summarize today's AI news for my engineering team.")


if __name__ == "__main__":
    asyncio.run(main())
