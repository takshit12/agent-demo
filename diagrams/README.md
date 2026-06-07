# Diagrams

A 21-diagram visual deep-dive for the session — styled as dark cards on white (mono-blue package
names, accent borders per framework). Each diagram is **inline SVG**, so it stays sharp at any
zoom; no internet, fonts, or build step.

| Part | Slides |
|------|--------|
| **I · Foundations** | the agent loop (ReAct) · tool-calling abstracted · memory abstracted |
| **II · Agentic architectures** | the 5 workflow patterns · agent & multi-agent patterns |
| **III · Choosing a framework** | the control ↔ batteries spectrum |
| **IV · Google ADK** | building blocks (LlmAgent / tools / agent types) · orchestration & multi-agent · runtime, state & deploy |
| **V · LangGraph** | graph = nodes + edges over state · channels, reducers & Pregel super-steps · persistence & deployment |
| **VI · Deep Agents** | the four pillars + project structure · the production middleware stack · backends & production engineering |
| **VII · Agno** | Agent OS in a constructor · teams, workflows & AgentOS |
| **VIII · LangSmith** | one pane of glass (native + OTEL) · the evaluation loop |
| **IX · Why Deep Agents is production-grade** | the comparison matrix · the production-grade checklist |

## View
```bash
open diagrams/index-redesign.html        # any browser; scroll through all 21
```

## Print / project (one slide per page)
A ready-made deck is here: **`agents-diagrams.pdf`**. To regenerate after editing `index-redesign.html`:
```bash
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new \
  --no-pdf-header-footer --print-to-pdf="diagrams/agents-diagrams.pdf" \
  "file://$PWD/diagrams/index-redesign.html"
```

Content is grounded in the verified installed packages — deepagents 0.6.8, langgraph 1.2.4,
google-adk 2.2.0, agno 2.6.12, langsmith 0.8.9 — plus official docs. The Deep Agents middleware
stack is taken directly from the real `deepagents/graph.py`; LangGraph's super-step / channel model
and ADK's agent types / services are from the official docs.
