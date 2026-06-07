# Diagrams

Eight self-contained visual explainers for the session — styled as dark cards on white
(mono-blue package names, accent borders per framework). Each diagram is **inline SVG**, so it
stays sharp at any zoom; no internet, fonts, or build step required.

| # | Diagram | Explains |
|---|---------|----------|
| 1 | The agent loop | the ReAct loop every framework shares |
| 2 | Tool-calling, abstracted | function → schema → bind → parse → run (handled for you) |
| 3 | Memory, abstracted | short-term checkpointer vs long-term store |
| 4 | The spectrum | control (LangGraph) ↔ batteries (Deep Agents), ADK & Agno between |
| 5 | Google ADK | tool → LlmAgent → Runner/Session → orchestration → deploy |
| 6 | LangGraph | the deployment layers + the StateGraph loop it runs |
| 7 | Deep Agents | the production middleware stack (planning, files, subagents, HITL…) |
| 8 | LangSmith | trace · evaluate · monitor · deploy (one pane of glass) |

## View
```bash
open diagrams/index.html        # any browser; scroll through all 8
```

## Print / project (one slide per page)
A ready-made deck is here: **`agents-diagrams.pdf`**. To regenerate after editing `index.html`:
```bash
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new \
  --no-pdf-header-footer --print-to-pdf="diagrams/agents-diagrams.pdf" \
  "file://$PWD/diagrams/index.html"
```

Content is grounded in the verified installed packages — deepagents 0.6.8, langgraph 1.2.4,
google-adk 2.2.0, agno 2.6.12, langsmith 0.8.9 (the Deep Agents stack is taken from the real
`deepagents/graph.py`).
