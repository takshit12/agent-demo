# ADK on LangSmith

The **shared use case** taken one step further on the deploy axis: the **ADK research agent**
(live web search via Tavily) wrapped so it deploys to LangSmith.

Google ADK doesn't deploy to LangSmith natively (it targets Vertex / Cloud Run). This folder wraps
an ADK `Runner` as a **LangGraph graph**, so it runs in LangGraph Studio and deploys to **LangSmith
Deployment** — and its session state persists through LangSmith.

Pattern: [`langchain-samples/adk-deployment-demo`](https://github.com/langchain-samples/adk-deployment-demo)
— `agent.py` calls `saf_sdk.adk.wrap(Runner(..., session_service=LangsmithSessionService()))`, and
`langgraph.json` registers it under the graph id `adk_research_agent`.

## Run
```bash
cd deploy/adk-on-langsmith
langgraph dev                       # local Agent Server + Studio (interactive, in the browser)
langgraph deploy --name adk-demo    # deploy to LangSmith Deployment
```
Needs `GOOGLE_API_KEY` (auto-mirrored to `GEMINI_API_KEY`) + `LANGSMITH_API_KEY` in the repo-root `.env`.

## Install (one-time)
```bash
pip install "deployments-wrap-sdk[google-adk]" "langgraph-cli[inmem]"
```

**Example prompt** (type it in Studio): *"Summarize the latest in open-source LLMs."* — the ADK
session/task state persists across turns on the thread via `LangsmithSessionService`.

**Verified (2026-06-07):** `langgraph dev` boots and registers `adk_research_agent` (the wrapped ADK
`Runner` is a `Pregel` graph). `deployments-wrap-sdk` installs and imports on Python 3.11.
