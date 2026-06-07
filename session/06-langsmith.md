# 06 · LangSmith — teaching script

**Folder:** `06-langsmith/` · **Needs:** `OPENAI_API_KEY` + `LANGSMITH_API_KEY` (+ `LANGSMITH_TRACING=true`)
**Three scripts:** `trace_demo.py` · `evaluate_demo.py` · `feedback_monitoring.py`

▶ **Say (open):** "Everything we built so far was a black box while it ran. LangSmith is the
glass box — and it's **framework-agnostic**: it traces ADK, LangGraph, Deep Agents, and Agno the
same way. Three moves: **trace**, **evaluate**, **monitor** — then deploy."

---

## 6A — Tracing (`trace_demo.py`)

### The code, walked
```python
os.environ.setdefault("LANGSMITH_TRACING", "true")        # the STRING "true"
os.environ.setdefault("LANGSMITH_PROJECT", "agents-workshop")

agent = create_react_agent(model=ChatOpenAI(model="gpt-4o-mini"), tools=[get_weather])

@traceable(name="my_custom_function")
def process_query(query: str) -> str: ...

client = wrap_openai(openai.OpenAI())
```
- **Set two env vars and tracing is on** — no code change to the agent. That's the whole setup.
- `@traceable` makes *any* plain function show up as a span.
- `wrap_openai` traces a raw OpenAI client (for code that isn't LangChain at all).

▶ **Say:** "Three ways in: automatic for LangChain/LangGraph, a decorator for your own functions,
a wrapper for raw SDK calls. Whatever your code, it can land in the trace tree."

### Run it
```bash
python 06-langsmith/trace_demo.py
```
### What you'll see (verified)
```
1) auto-traced LangGraph agent:
    The weather in Bengaluru is currently 28°C with light clouds.
2) @traceable function: processed: HELLO WORKSHOP
3) wrap_openai raw client:
    Hello to the talented minds at the Bengaluru engineering workshop...
```
▶ **Do then say:** *Open https://smith.langchain.com → project `agents-workshop`.* "Here's the same
run as a **waterfall**: each node, its latency, token counts, and the exact input/output messages.
This is what you stare at when an agent misbehaves."

---

## 6B — Datasets + evaluation (`evaluate_demo.py`)  ← the centerpiece

### The code, walked
```python
ls_client.create_examples(dataset_id=ds.id, examples=[
    {"inputs": {"question": "What is 12 * 12?"}, "outputs": {"answer": "144"}}, ...
])

def target(inputs):            # the app under test
    return {"output": agent.invoke(...)[...].content}

def keyword_match(inputs, outputs, reference_outputs):     # heuristic evaluator
    return {"key": "keyword_match", "score": 1 if ... else 0}

def llm_judge(inputs, outputs, reference_outputs):         # LLM-as-judge
    ...gpt-4o-mini scores 0/1...

results = ls_client.evaluate(target, data="agent-workshop-evals",
                             evaluators=[keyword_match, llm_judge], experiment_prefix="workshop-run")
```
- A **dataset** of question/answer examples (note the *current* evaluator signature:
  `(inputs, outputs, reference_outputs)`).
- **Two evaluators**: a cheap heuristic and an LLM grading the answer.
- `evaluate(...)` runs the agent over every example and scores each — an **experiment**.

### Run it
```bash
python 06-langsmith/evaluate_demo.py
```
### What you'll see (verified)
```
View the evaluation results for experiment: 'workshop-run-45707dcb' at:
https://smith.langchain.com/o/.../datasets/.../compare?selectedSessions=...
<ExperimentResults workshop-run-45707dcb>
```
▶ **Do then say:** *Open that compare URL.* "Every row is an example; every column is an evaluator
score. Change a prompt, run it again, and LangSmith lets you compare experiments **side by side**.
This is how you stop saying 'it feels better' and start *measuring* it."

---

## 6C — Monitoring + human feedback (`feedback_monitoring.py`)

### The code, walked
```python
agent.invoke({...}, config={"tags": ["workshop"], "metadata": {"user_id": "alice"}})
runs = client.list_runs(project_name=PROJECT, filter='has(tags, "workshop")')
client.create_feedback(run_id=recent[0].id, key="thumbs_up", score=1, comment="Great answer")
with tracing_context(enabled=False):
    agent.invoke({...})    # NOT traced
```
- **Tag/metadata** a run, **filter** runs programmatically, attach **human feedback**, and **skip
  tracing** for test runs.

### Run it
```bash
python 06-langsmith/feedback_monitoring.py
```
### What you'll see (verified)
```
runs tagged 'workshop': 15
feedback attached to run: 019e9f53-d868-7c32-...
done — open project agents-workshop in LangSmith
```
▶ **Do then say:** "Tags become filters in the UI; feedback becomes a score you can chart and
later use to build eval sets. This is the production loop — alert on errors, watch cost and p95
latency, collect thumbs-up/down, feed it back into evals."

---

## And then — deploy (hand off to `07-deployment-no-code.md`)
▶ **Say:** "Tracing and evals are how you trust an agent. The last question is where it *runs*.
LangGraph and Deep Agents deploy **into LangSmith** itself; ADK deploys to Vertex; Agno runs on
any container — and all of them report **back** into this same dashboard. One place to watch
everything you built today."

---

## Test / exercise
- Add `tags=["<your-name>"]` to a couple of `06` runs, then find them in the UI with
  `has(tags, "<your-name>")`.
- Attach a `thumbs_down` to one run with a comment; find it on the run's feedback tab.
