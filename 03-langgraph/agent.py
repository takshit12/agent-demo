"""LangGraph — graph-native agents (Workshop Segment 3).

A research assistant (live web search via Tavily) shown three ways — the SAME
ReAct loop, with LangGraph's signature step further: memory + you own the loop.
  A) hand-built StateGraph      — you own the nodes, edges, and state
  B) create_agent               — the prebuilt version (3 lines)
  C) memory via a checkpointer  — same thread_id -> the agent remembers

Run:
    python agent.py        # needs OPENAI_API_KEY

Note: LangGraph's `create_react_agent` is deprecated in 1.x; the prebuilt
ReAct agent now lives at `from langchain.agents import create_agent`
(param `prompt` -> `system_prompt`). This file uses the current API.
"""

from __future__ import annotations

from typing import Annotated, TypedDict

from dotenv import load_dotenv

load_dotenv()

from langchain.agents import create_agent  # prebuilt ReAct agent (replaces langgraph.prebuilt.create_react_agent)
from langchain_core.messages import HumanMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from tavily import TavilyClient

OPENAI_MODEL = "gpt-4o-mini"


_tavily = TavilyClient()  # reads TAVILY_API_KEY from the environment (after load_dotenv())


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


# Batteries-included alternative: `from langchain_tavily import TavilySearch; TavilySearch(max_results=3)`.
# We use the custom @tool web_search as the primary tool; append more tools here as needed.
TOOLS = [web_search]
llm = ChatOpenAI(model=OPENAI_MODEL, temperature=0)


# ---- A) Hand-built StateGraph (the ReAct loop, explicit) ----
class State(TypedDict):
    messages: Annotated[list, add_messages]


_model_with_tools = llm.bind_tools(TOOLS)


def call_model(state: State):
    return {"messages": [_model_with_tools.invoke(state["messages"])]}


def should_continue(state: State):
    return "tools" if getattr(state["messages"][-1], "tool_calls", None) else END


def build_graph():
    b = StateGraph(State)
    b.add_node("call_model", call_model)
    b.add_node("tools", ToolNode(TOOLS))
    b.add_edge(START, "call_model")
    b.add_conditional_edges("call_model", should_continue, {"tools": "tools", END: END})
    b.add_edge("tools", "call_model")
    return b.compile()


def demo_stategraph():
    print("\n[A] hand-built StateGraph")
    graph = build_graph()
    out = graph.invoke({"messages": [HumanMessage("What is the latest stable Python version?")]})
    print("   ", out["messages"][-1].content)


# ---- B) create_agent: the same loop, prebuilt ----
def demo_prebuilt():
    print("\n[B] create_agent (prebuilt — 3 lines)")
    agent = create_agent(model=llm, tools=TOOLS, system_prompt="You are a research assistant. Use web_search for current facts and cite sources.")
    out = agent.invoke({"messages": [{"role": "user", "content": "Who created the Rust programming language, and what is it used for?"}]})
    print("   ", out["messages"][-1].content)


# ---- C) memory via a checkpointer (same thread_id -> remembers) ----
def demo_memory():
    print("\n[C] memory across turns (InMemorySaver + thread_id)")
    agent = create_agent(model=llm, tools=TOOLS, checkpointer=InMemorySaver())
    cfg = {"configurable": {"thread_id": "alice"}}
    r1 = agent.invoke({"messages": [{"role": "user", "content": "My name is Alice and I'm researching LangGraph for my team."}]}, cfg)
    print("    turn 1:", r1["messages"][-1].content)
    r2 = agent.invoke({"messages": [{"role": "user", "content": "Based on what I'm researching, what should I read next?"}]}, cfg)
    print("    turn 2:", r2["messages"][-1].content)


# ---- Module-level graph for `langgraph dev` / LangGraph Studio (the interactive UI) ----
# Exported so langgraph.json can serve it. No checkpointer here — the dev server and the
# LangSmith deployment inject durable, thread-scoped persistence automatically.
graph = create_agent(
    model=llm,
    tools=TOOLS,
    system_prompt=(
        "You are a research assistant. For anything needing current or factual "
        "information, use the web_search tool, then answer concisely and cite the "
        "source URLs you used."
    ),
)


if __name__ == "__main__":
    demo_stategraph()
    demo_prebuilt()
    demo_memory()
