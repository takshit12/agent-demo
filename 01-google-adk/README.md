# 01 · Google ADK

Google's **Agent Development Kit** — a code-first Python framework for building, evaluating, and
deploying agents (Gemini-native; deploys to Cloud Run / Vertex AI).

**The shared use case:** a research assistant powered by live web search (Tavily).
**ADK's step further:** the same agent, *and* a `Workflow` pipeline that chains two agents.

`research_agent/agent.py` builds:
- a single `LlmAgent` with a custom function tool (`web_search`, backed by Tavily), run via
  `Runner` + `run_async`
- a `Workflow` pipeline (researcher → summarizer) — ADK 2.x's graph engine

## Run
```bash
pip install -r requirements.txt                # or use the repo-root venv
python 01-google-adk/research_agent/agent.py   # script: needs GOOGLE_API_KEY + TAVILY_API_KEY
```
Or the browser UI (what we use in the demo): `adk web 01-google-adk` → pick the **`research_agent`** app.

**Example prompt:** *"What are the most popular AI agent frameworks in 2026?"*

## Notice
- A **custom tool is just a typed, docstring-ed function** — ADK auto-wraps it as a `FunctionTool`.
- The run loop is `Runner` + `InMemorySessionService` + `runner.run_async(...)`, keeping the event
  where `event.is_final_response()` is true.
- ADK 2.x note: pipelines use the graph-based `Workflow` — `edges=[("START", researcher, summarizer)]`
  wires an unconditional sequential chain (the older 1.x `SequentialAgent` primitive is superseded).

**Verified:** ✅ runs end-to-end on Gemini (`gemini-flash-latest`).
