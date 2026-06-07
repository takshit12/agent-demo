# 06 · LangSmith — trace, evaluate, deploy

LangSmith is the **framework-agnostic** observability + evaluation layer for everything above
(it traces ADK, LangGraph, and Deep Agents the same way).

**The shared use case:** a research assistant powered by live web search (Tavily).
**LangSmith's step further:** **trace and evaluate** that research agent — every `web_search` and
LLM step shows up in the trace tree, and a dataset of research questions gets graded by a heuristic
*and* an LLM-as-judge.

| Script | Shows |
|--------|-------|
| `trace_demo.py` | auto-tracing the research agent (`create_agent` + `web_search`), `@traceable`, `wrap_openai` |
| `evaluate_demo.py` | a research-question dataset + heuristic + LLM-judge evaluators + `evaluate()` |
| `feedback_monitoring.py` | tags/metadata, `list_runs` filters, `create_feedback`, `tracing_context` |
| `deploy/` | how to ship agents (LangGraph Platform + Fleet export-to-code) |

## Run
```bash
pip install -r requirements.txt
export LANGSMITH_TRACING=true            # the STRING "true"
python trace_demo.py                     # needs OPENAI_API_KEY + LANGSMITH_API_KEY + TAVILY_API_KEY
python evaluate_demo.py
python feedback_monitoring.py
```
Runs land in the LangSmith project **`agents-workshop`** (https://smith.langchain.com).
**Example prompt (traced):** *"What are the most popular AI agent frameworks in 2026?"*

## Notice
- Evaluators use the **current** signature `(inputs, outputs, reference_outputs)`; `create_examples`
  takes `examples=[{"inputs":…, "outputs":…}]`.
- `tracing_context(enabled=False)` skips tracing for a block (test/eval runs).

**Verified:** ✅ all three scripts run; traces + a dataset + graded experiments land in LangSmith.
