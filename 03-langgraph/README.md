# 03 · LangGraph

LangGraph gives you **explicit control over the agent loop** as a graph of nodes + edges over
shared state. `agent.py` shows the same ReAct loop three ways:

- **A** — hand-built `StateGraph` (you own `call_model`, `ToolNode`, the conditional edge)
- **B** — `create_react_agent` (the prebuilt version in 3 lines)
- **C** — memory via `InMemorySaver` (same `thread_id` → it remembers across turns)

## Run
```bash
pip install -r requirements.txt
python agent.py                          # needs OPENAI_API_KEY
```

## Notice
- Short-term memory = a **checkpointer** (thread-scoped); long-term = a **store** (cross-thread).
- `create_react_agent` is deprecated in LangGraph 1.x → `from langchain.agents import create_agent`
  (`prompt` → `system_prompt`). It still works; the script uses it and notes the successor.

**Verified:** ✅ all three demos run; the memory demo recalls "Bengaluru" across turns.
