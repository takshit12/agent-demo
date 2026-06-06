"""LangSmith — tracing (Workshop Segment 6A).

With LANGSMITH_TRACING=true + LANGSMITH_API_KEY set, LangChain/LangGraph runs auto-trace.
Also shows @traceable for any function and wrap_openai for the raw OpenAI client.

Run:
    python trace_demo.py     # needs OPENAI_API_KEY + LANGSMITH_API_KEY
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
from langgraph.prebuilt import create_react_agent
from langsmith import traceable
from langsmith.wrappers import wrap_openai


@tool
def get_weather(city: str) -> str:
    """Get the current weather for a given city (mock)."""
    return f"{city}: 28C, light clouds"


agent = create_react_agent(model=ChatOpenAI(model="gpt-4o-mini", temperature=0), tools=[get_weather])


@traceable(name="my_custom_function")
def process_query(query: str) -> str:
    """A plain function we want to see as a span in the trace tree."""
    return f"processed: {query.upper()}"


if __name__ == "__main__":
    print("1) auto-traced LangGraph agent:")
    out = agent.invoke({"messages": [HumanMessage("What's the weather in Bengaluru?")]})
    print("   ", out["messages"][-1].content)

    print("2) @traceable function:", process_query("hello workshop"))

    print("3) wrap_openai raw client:")
    client = wrap_openai(openai.OpenAI())
    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": "Say hi to a Bengaluru engineering workshop in one sentence."}],
    )
    print("   ", resp.choices[0].message.content)
    print("\nOpen https://smith.langchain.com -> project 'agents-workshop' to see these traces.")
