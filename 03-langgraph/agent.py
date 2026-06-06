"""LangGraph — graph-native agents (Workshop Segment 3).

Three progressive views of the SAME ReAct loop:
  A) hand-built StateGraph      — you own the nodes, edges, and state
  B) create_react_agent         — the prebuilt version (3 lines)
  C) memory via a checkpointer  — same thread_id -> the agent remembers

Run:
    python agent.py        # needs OPENAI_API_KEY

Note: create_react_agent is deprecated in LangGraph 1.x in favour of
`from langchain.agents import create_agent` (param `prompt` -> `system_prompt`).
It still works and is shown here; switch when you're ready.
"""

from __future__ import annotations

from typing import Annotated, TypedDict

from dotenv import load_dotenv

load_dotenv()

from langchain_core.messages import HumanMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, create_react_agent

OPENAI_MODEL = "gpt-4o-mini"


@tool
def get_weather(city: str) -> str:
    """Get the current weather for a given city (mock)."""
    table = {"bengaluru": "28C, light clouds", "london": "14C, drizzle"}
    return table.get(city.lower(), f"Weather for {city}: 25C, clear (mock).")


@tool
def calculate(expression: str) -> str:
    """Safely evaluate a basic arithmetic expression, e.g. '2 * (3 + 4)'."""
    import ast
    import operator as op

    ops = {ast.Add: op.add, ast.Sub: op.sub, ast.Mult: op.mul,
           ast.Div: op.truediv, ast.Pow: op.pow, ast.USub: op.neg}

    def ev(node):
        if isinstance(node, ast.Constant):
            return node.value
        if isinstance(node, ast.BinOp):
            return ops[type(node.op)](ev(node.left), ev(node.right))
        if isinstance(node, ast.UnaryOp):
            return ops[type(node.op)](ev(node.operand))
        raise ValueError("unsupported expression")

    try:
        return str(ev(ast.parse(expression, mode="eval").body))
    except Exception as e:
        return f"error: {e}"


TOOLS = [get_weather, calculate]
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
    out = graph.invoke({"messages": [HumanMessage("What's the weather in Bengaluru?")]})
    print("   ", out["messages"][-1].content)


# ---- B) create_react_agent: the same loop, prebuilt ----
def demo_prebuilt():
    print("\n[B] create_react_agent (prebuilt — 3 lines)")
    agent = create_react_agent(model=llm, tools=TOOLS, prompt="You are a helpful assistant.")
    out = agent.invoke({"messages": [{"role": "user", "content": "Weather in London, then 5**3?"}]})
    print("   ", out["messages"][-1].content)


# ---- C) memory via a checkpointer (same thread_id -> remembers) ----
def demo_memory():
    print("\n[C] memory across turns (InMemorySaver + thread_id)")
    agent = create_react_agent(model=llm, tools=TOOLS, checkpointer=InMemorySaver())
    cfg = {"configurable": {"thread_id": "alice"}}
    r1 = agent.invoke({"messages": [{"role": "user", "content": "My name is Alice and I live in Bengaluru."}]}, cfg)
    print("    turn 1:", r1["messages"][-1].content)
    r2 = agent.invoke({"messages": [{"role": "user", "content": "What's the weather where I live?"}]}, cfg)
    print("    turn 2:", r2["messages"][-1].content)


if __name__ == "__main__":
    demo_stategraph()
    demo_prebuilt()
    demo_memory()
