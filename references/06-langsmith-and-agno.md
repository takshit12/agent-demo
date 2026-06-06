# LangSmith & Agno — verified notes

Sources: [trace-with-langgraph](https://docs.langchain.com/langsmith/trace-with-langgraph) ·
[annotate-code](https://docs.langchain.com/langsmith/annotate-code) ·
[evaluate-llm-application](https://docs.langchain.com/langsmith/evaluate-llm-application) ·
[reference.langchain.com](https://reference.langchain.com/python/langsmith/) ·
[docs.agno.com](https://docs.agno.com/introduction). Verified 2026-06-07.

> All `docs.smith.langchain.com/...` URLs now **redirect** to `docs.langchain.com/langsmith/...`.

## Tracing

```bash
export LANGSMITH_TRACING=true        # the STRING "true", not boolean True
export LANGSMITH_API_KEY=<key>
export LANGSMITH_PROJECT=agents-workshop   # destination project (defaults to "default")
```

Once set, LangChain/LangGraph runnables auto-trace — no code change. `@traceable` and `tracing_context`:

```python
from langsmith import traceable, tracing_context

@traceable(run_type="tool", name="Retrieve Context")
def my_tool(question: str) -> str: ...

my_tool("...", langsmith_extra={"tags": ["prod"], "metadata": {"env": "demo"}})  # tags/metadata at call time

with tracing_context(enabled=False):   # disable tracing for a block
    ...
```

Trace a raw OpenAI client: `from langsmith.wrappers import wrap_openai; client = wrap_openai(OpenAI())`.

## Datasets + evaluation (CURRENT API)

```python
from langsmith import Client
ls_client = Client()

dataset = ls_client.create_dataset(dataset_name="agent-workshop-evals")
ls_client.create_examples(                       # examples=[{"inputs":..,"outputs":..}], NOT parallel lists
    dataset_id=dataset.id,
    examples=[
        {"inputs": {"question": "What is 12 * 12?"}, "outputs": {"answer": "144"}},
    ],
)

# Evaluator: params named (inputs, outputs, reference_outputs); return a primitive OR {"key","score"}
def keyword_match(inputs: dict, outputs: dict, reference_outputs: dict) -> dict:
    return {"key": "keyword_match",
            "score": 1 if reference_outputs["answer"].lower() in outputs["output"].lower() else 0}

def target(inputs: dict) -> dict:                # the app under test: takes inputs dict, returns outputs dict
    ...

results = ls_client.evaluate(                    # target is positional-only; or `from langsmith import evaluate`
    target,
    data="agent-workshop-evals",
    evaluators=[keyword_match],
    max_concurrency=2,                           # default is 0 (serial) since SDK v0.2
    experiment_prefix="workshop-run-1",
)
```

**Evaluator signature changed in SDK v0.2:** NEW is `(inputs, outputs, reference_outputs)`; the LEGACY `(run, example) -> {"key","score"}` form still works (auto-detected by parameter names — don't mix). Other v0.2 changes: `max_concurrency` default `0`; a string `data=` is checked as a dataset **ID** (UUID) before name.

## Monitoring + feedback

```python
ls_client.list_runs(project_name="agents-workshop", filter='has(tags, "workshop")')
ls_client.create_feedback(run_id=run_id, key="thumbs_up", score=1, comment="Great answer")
```

Add tags/metadata at invoke time via `config={"tags": [...], "metadata": {...}}`.

## Agno (conceptual)

**`agno`** — latest **2.6.12**, Python `>=3.7`. Positioned as *"an SDK and runtime for building your own agent platform"*; the runtime is **AgentOS**. Model-agnostic ("any model, any provider", 40+ models / 20+ providers).

Three things Agno persists (verbatim trio): **Sessions · User Memories · Knowledge**

1. **Sessions** — conversation history for continuity (DB classes `SqliteDb`, `PostgresDb`; "SQLite for dev, Postgres for prod").
2. **User Memories** — cross-session learned user facts ("Memory ≠ Session History"); managed by `MemoryManager`.
3. **Knowledge** — RAG over documents.

## Honesty flags

- LangSmith docs literally use placeholder model ids (`gpt-5.4`, `gpt-5.4-mini`) — swap for `gpt-4o-mini` at runtime.
- `LANGSMITH_PROJECT` is documented on other pages, not the `trace-with-langgraph` page (which also shows optional `LANGSMITH_WORKSPACE_ID`).
- Agno's canonical layer names are **Sessions / User Memories / Knowledge** (a slide saying "Storage / Memory / Knowledge" maps correctly but isn't the verbatim wording).
