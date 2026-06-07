# 03 · LangGraph — teaching script

**Folder:** `03-langgraph/` · **Run:** `python 03-langgraph/agent.py` · **Needs:** `OPENAI_API_KEY`

▶ **Say (open):** "LangGraph is the opposite end from a batteries-included harness: here the
agent loop **is a graph you own** — nodes, edges, and a shared state. We'll build the *same*
ReAct loop three ways: by hand, prebuilt, and then with memory bolted on."

---

## The code, walked

### Tools
```python
@tool
def get_weather(city: str) -> str:
    """Get the current weather for a given city (mock)."""
    ...

@tool
def calculate(expression: str) -> str:
    """Safely evaluate a basic arithmetic expression, e.g. '2 * (3 + 4)'."""
    ...
```
- The `@tool` decorator builds the JSON schema from the signature + docstring (Phase 1 again).

### A — the loop, by hand
```python
class State(TypedDict):
    messages: Annotated[list, add_messages]

def call_model(state):  # the "reason" node
    return {"messages": [_model_with_tools.invoke(state["messages"])]}

def should_continue(state):  # the router
    return "tools" if getattr(state["messages"][-1], "tool_calls", None) else END

b = StateGraph(State)
b.add_node("call_model", call_model)
b.add_node("tools", ToolNode(TOOLS))
b.add_edge(START, "call_model")
b.add_conditional_edges("call_model", should_continue, {"tools": "tools", END: END})
b.add_edge("tools", "call_model")
```
Walk it line by line:
- `State` — the graph's memory; `add_messages` means new messages **append**, not overwrite.
- `call_model` — the **Reason** step: ask the model (with tools bound).
- `should_continue` — the **router**: if the model asked for a tool, go to `tools`; else stop.
- `ToolNode(TOOLS)` — the **Act** step, prebuilt: it parses the tool call, runs it, appends the result.
- The edges wire the cycle: start → model → (tools → model)\* → end.

▶ **Say:** "*This* is the ReAct loop, fully exposed. Five nodes/edges. Every framework today is
some version of this graph — LangGraph just lets you see and shape it."

### B — the same loop, prebuilt
```python
agent = create_react_agent(model=llm, tools=TOOLS, prompt="You are a helpful assistant.")
```
- One line replaces the whole graph above.

▶ **Say:** "Same loop, three lines. And note: `create_react_agent` is deprecated in LangGraph 1.x
in favour of `from langchain.agents import create_agent` (`prompt` → `system_prompt`). It still
works; we show it because it's the loop you just built, pre-assembled."

### C — memory, added with one argument
```python
agent = create_react_agent(model=llm, tools=TOOLS, checkpointer=InMemorySaver())
cfg = {"configurable": {"thread_id": "alice"}}
agent.invoke({...turn 1...}, cfg)
agent.invoke({...turn 2...}, cfg)
```
- `checkpointer=InMemorySaver()` + the same `thread_id` = Phase 2 short-term memory.

▶ **Say:** "One argument turns a stateless agent into a stateful one. Swap `InMemorySaver` for a
SQLite or Postgres saver and the *same agent* persists across restarts — no other change."

---

## Run it
```bash
python 03-langgraph/agent.py
```

## What you'll see (verified)
```
[A] hand-built StateGraph
    The weather in Bengaluru is currently 28°C with light clouds.

[B] create_react_agent (prebuilt — 3 lines)
    The current weather in London is 14°C with drizzle. Additionally, 5^3 is 125.

[C] memory across turns (InMemorySaver + thread_id)
    turn 1: Nice to meet you, Alice! How can I assist you today?
    turn 2: The current weather in Bengaluru is 28°C with light clouds...
```
▶ **Say after:** "Look at [C], turn 2. We asked 'weather where I live' — it answered **Bengaluru**.
We never repeated the city; the checkpointer replayed turn 1's state. *That's* memory — a
checkpoint keyed by thread id, not a trick in the prompt."

---

## Test / exercise
- **Change the `thread_id` in turn 2** to something new and re-run — turn 2 forgets Bengaluru.
  Ask the room *why* (different thread = different checkpoint = no shared state).
- Swap `create_react_agent` for `from langchain.agents import create_agent` (use `system_prompt=`)
  and confirm it behaves identically — that's the forward-looking API.

▶ **Say (transition):** "You just *built* the loop. Now let's see what it looks like when the
loop is already a full production harness — Deep Agents."
