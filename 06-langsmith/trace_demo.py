"""LangSmith — tracing the research assistant (Workshop Segment 6A).

The shared workshop use case: a research assistant powered by live web search (Tavily).
With LANGSMITH_TRACING=true + LANGSMITH_API_KEY set, LangChain/LangGraph runs auto-trace,
so every web_search tool call and LLM step shows up in the trace tree.
Also shows @traceable for any function and wrap_openai for the raw OpenAI client.

Run:
    python trace_demo.py     # needs OPENAI_API_KEY + LANGSMITH_API_KEY + TAVILY_API_KEY
Then open https://smith.langchain.com -> project 'agents-workshop'.
"""

from __future__ import annotations

import os

from dotenv import load_dotenv

load_dotenv()
os.environ.setdefault("LANGSMITH_TRACING", "true")        # the STRING "true"
os.environ.setdefault("LANGSMITH_PROJECT", "agents-workshop")

import openai
from langchain_core.messages import HumanMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langchain.agents import create_agent
from langsmith import traceable
from langsmith.wrappers import wrap_openai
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


@traceable(name="my_custom_function")
def process_query(query: str) -> str:
    """A plain function we want to see as a span in the trace tree."""
    return f"processed: {query.upper()}"


if __name__ == "__main__":
    print("1) auto-traced research agent (create_agent + web_search):")
    out = agent.invoke(
        {"messages": [HumanMessage("What are the most popular AI agent frameworks in 2026?")]}
    )
    print("   ", out["messages"][-1].content)

    print("2) @traceable function:", process_query("hello workshop"))

    print("3) wrap_openai raw client:")
    client = wrap_openai(openai.OpenAI())
    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": "In one sentence, describe what a research assistant agent does."}],
    )
    print("   ", resp.choices[0].message.content)
    print("\nOpen https://smith.langchain.com -> project 'agents-workshop' to see these traces.")
