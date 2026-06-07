# ruff: noqa
# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models import Gemini
from google.genai import types
from tavily import TavilyClient

import os

# --- Workshop edit: run on an AI Studio API key instead of Vertex AI. ---
# The generated `adk` template defaults to Vertex AI (google.auth.default() + a GCP
# project). Attendees have an AI Studio GOOGLE_API_KEY, so use the API-key path instead.
# (To use Vertex/GCP later, restore the original google.auth.default() block.)
os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "False"
if os.getenv("GOOGLE_API_KEY") and not os.getenv("GEMINI_API_KEY"):
    os.environ["GEMINI_API_KEY"] = os.environ["GOOGLE_API_KEY"]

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


root_agent = Agent(
    name="root_agent",
    model=Gemini(
        model="gemini-flash-latest",
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    instruction=(
        "You are a research assistant. For any question that needs current or "
        "factual information, call the web_search tool, then answer concisely and "
        "cite the sources you used."
    ),
    tools=[web_search],
)

app = App(
    root_agent=root_agent,
    name="app",
)
