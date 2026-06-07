# 03 · LangGraph

LangGraph gives you **explicit control over the agent loop** as a graph of nodes + edges over
shared state.

**The shared use case:** a research assistant powered by live web search (Tavily).
**LangGraph's step further:** the research agent as a graph you own — plus **MEMORY**: with a
checkpointer and a stable `thread_id`, the agent **remembers across turns**.

`agent.py` shows the same `web_search` ReAct loop three ways:

- **A** — hand-built `StateGraph` (you own `call_model`, `ToolNode`, the conditional edge)
- **B** — `create_agent` (the prebuilt version in 3 lines)
- **C** — memory via `InMemorySaver` (same `thread_id` → it remembers across turns)

## Run
```bash
pip install -r requirements.txt
python agent.py                          # needs OPENAI_API_KEY + TAVILY_API_KEY
```
**Example prompt:** *"What is the latest stable Python version?"* — then, in a thread with memory:
*"My name is Alice and I'm researching LangGraph"* → *"based on what I'm researching, what should
I read next?"* (it recalls the topic).

For the interactive graph view, run `langgraph dev` here (graph id `langgraph_agent`) and open
LangGraph Studio — see [`DEMO_RUNBOOK.md`](../DEMO_RUNBOOK.md).

## Notice
- Short-term memory = a **checkpointer** (thread-scoped); long-term = a **store** (cross-thread).
- `create_agent` (`from langchain.agents import create_agent`) is the current prebuilt ReAct agent;
  use `system_prompt=`. Its predecessor `create_react_agent` was deprecated in LangGraph 1.x
  (`prompt` → `system_prompt`); the script uses `create_agent`.

**Verified:** ✅ all three demos run; the memory demo recalls "Bengaluru" across turns.
