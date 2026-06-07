# LangSmith & Agno — verified notes

Sources: [trace-with-langgraph](https://docs.langchain.com/langsmith/trace-with-langgraph) ·
[annotate-code](https://docs.langchain.com/langsmith/annotate-code) ·
[evaluate-llm-application](https://docs.langchain.com/langsmith/evaluate-llm-application) ·
[reference.langchain.com](https://reference.langchain.com/python/langsmith/) ·
[docs.agno.com](https://docs.agno.com/introduction). Verified 2026-06-07.

> All `docs.smith.langchain.com/...` URLs now **redirect** to `docs.langchain.com/langsmith/...`.

The workshop's LangSmith segment traces and evaluates the shared **research agent**.
`06-langsmith/`: `trace_demo.py` (auto-traced runs into project **`agents-workshop`**),
`evaluate_demo.py` (dataset **`research-agent-evals`**), and `feedback_monitoring.py`
(list runs + attach feedback).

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

dataset = ls_client.create_dataset(dataset_name="research-agent-evals")
ls_client.create_examples(                       # examples=[{"inputs":..,"outputs":..}], NOT parallel lists
    dataset_id=dataset.id,
    examples=[
        {"inputs": {"question": "Which company makes the LangGraph framework?"},
         "outputs": {"answer": "LangChain"}},
    ],
)

# Evaluator: params named (inputs, outputs, reference_outputs); return a primitive OR {"key","score"}
def keyword_match(inputs: dict, outputs: dict, reference_outputs: dict) -> dict:
    return {"key": "keyword_match",
            "score": 1 if reference_outputs["answer"].lower() in outputs["output"].lower() else 0}

def target(inputs: dict) -> dict:                # the app under test: the research agent answering inputs
    ...

results = ls_client.evaluate(                    # target is positional-only; or `from langsmith import evaluate`
    target,
    data="research-agent-evals",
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

### How the workshop uses this — the research assistant + durable personalization

`05-agno/` builds the same research assistant (model `gpt-4o-mini`, the shared
`web_search` tool) and adds Agno's signature: **durable cross-session personalization**.
Verified against the Agno 2.x docs via context7:

```python
from agno.agent import Agent
from agno.db.sqlite import SqliteDb

agent = Agent(
    model=OpenAIChat(id="gpt-4o-mini"),
    tools=[web_search],
    db=SqliteDb(db_file="tmp/agno.db"),  # Sessions: history persisted to SQLite
    enable_user_memories=True,           # User Memories: cross-session facts (MemoryManager)
    add_history_to_context=True,         # feed prior turns back into context
)
```

- `enable_user_memories=True` is the v2 way to turn on user memories on an `Agent`
  with a `db` (confirmed in the Agno v2 migration docs). `update_memory_on_run=True`
  is the newer alias that runs the `MemoryManager` after each response — either lets
  the agent learn lasting facts about the user.
- Because memories + session history live in `SqliteDb`, re-running in a NEW process
  still recalls the user. Persona for the demo: **Alice** (her name + "short, bulleted
  summaries" preference are remembered across runs).
- Served via **AgentOS**: `AgentOS(agents=[agent]).get_app()` exposes the agent as a
  FastAPI service (sessions, memory, a control plane) — see `05-agno/agent_os.py`.

## Honesty flags

- LangSmith docs literally use placeholder model ids (`gpt-5.4`, `gpt-5.4-mini`) — swap for `gpt-4o-mini` at runtime.
- `LANGSMITH_PROJECT` is documented on other pages, not the `trace-with-langgraph` page (which also shows optional `LANGSMITH_WORKSPACE_ID`).
- Agno's canonical layer names are **Sessions / User Memories / Knowledge** (a slide saying "Storage / Memory / Knowledge" maps correctly but isn't the verbatim wording).
