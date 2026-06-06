# LangGraph — verified notes

Sources: [workflows-agents](https://docs.langchain.com/oss/python/langgraph/workflows-agents) ·
[add-memory](https://docs.langchain.com/oss/python/langgraph/add-memory) ·
[reference.langchain.com](https://reference.langchain.com/python/) · PyPI. Verified 2026-06-07.

> **All old `langchain-ai.github.io/langgraph/...` URLs now redirect** to `docs.langchain.com/oss/python/...`.

**`langgraph`** — latest **1.2.4** (Jun 2 2026), Python `>=3.10`.
**`langgraph-prebuilt`** — latest **1.1.0**; it physically contains `create_react_agent` (re-exported via `langgraph.prebuilt`).

## HEADLINE: `create_react_agent` is deprecated

It still imports and runs (`from langgraph.prebuilt import create_react_agent`) but is **deprecated in v1.0** in favour of **`create_agent`**:

```python
from langchain.agents import create_agent
agent = create_agent(model="openai:gpt-4o-mini", tools=[...], system_prompt="You are helpful.")
```

Parameter rename to teach: **`prompt=`** (legacy `create_react_agent`) → **`system_prompt=`** (new `create_agent`). `pre_model_hook`/`post_model_hook` → `middleware`.

## Hand-built StateGraph (all imports primary-source verified)

```python
from typing_extensions import TypedDict, Annotated
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode      # confirmed import path
from langchain_core.messages import HumanMessage

class State(TypedDict):
    messages: Annotated[list, add_messages]

def call_model(state): ...
def should_continue(state):
    return "tools" if state["messages"][-1].tool_calls else END

b = StateGraph(State)
b.add_node("call_model", call_model)
b.add_node("tools", ToolNode(TOOLS))
b.add_edge(START, "call_model")
b.add_conditional_edges("call_model", should_continue, {"tools": "tools", END: END})
b.add_edge("tools", "call_model")
graph = b.compile()
graph.invoke({"messages": [HumanMessage("...")]})
for chunk in graph.stream({...}, stream_mode="values"): ...
```

`MessagesState` (a prebuilt `{"messages": ...}` state) is importable from `langgraph.graph`.

## Memory / persistence

```python
from langgraph.checkpoint.memory import InMemorySaver   # v1 name (NOT MemorySaver — that's v0)
from langgraph.store.memory import InMemoryStore         # long-term, cross-thread store (BaseStore)

agent = create_agent("openai:gpt-4o-mini", tools=[], checkpointer=InMemorySaver())
cfg = {"configurable": {"thread_id": "1"}}   # required whenever a checkpointer is set
agent.invoke({"messages": [{"role": "user", "content": "My name is Bob."}]}, cfg)
agent.invoke({"messages": [{"role": "user", "content": "What's my name?"}]}, cfg)  # -> "Bob"
```

- **Checkpointer** = short-term, **thread-scoped** memory (one conversation).
- **Store** = long-term, **cross-thread** memory (across users/sessions).

## Pattern vocabulary (LangGraph's own docs)

Prompt chaining · Parallelization · Routing · Orchestrator-worker · Evaluator-optimizer · Agents (tool-calling loop). "ReAct" survives only in the `create_react_agent` name; "planning"/"reflection" are community names, **not** named LangGraph pattern pages.

## Honesty flags

- `MemorySaver` (v0) was not confirmed as a v1 alias — prefer `InMemorySaver`.
- `tools_condition`/`ToolNode` on the new docs domain: `ToolNode` is confirmed (`langgraph.prebuilt`); a custom `should_continue` avoids depending on `tools_condition`.
