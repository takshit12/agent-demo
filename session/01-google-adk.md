# 01 · Google ADK — teaching script

**Folder:** `01-google-adk/` · **Run:** `python 01-google-adk/agent.py` · **Needs:** `GOOGLE_API_KEY`

▶ **Say (open):** "Google's Agent Development Kit is the code-first, Gemini-native framework.
We'll build a news agent — one tool, one agent — then chain two agents into a pipeline. Watch
how little of this is *plumbing*."

---

## The code, walked

### Imports
```python
from google.adk.agents import LlmAgent
from google.adk.agents.sequential_agent import SequentialAgent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
```
- `LlmAgent` — one reasoning agent (model + instruction + tools).
- `SequentialAgent` — runs agents in order.
- `Runner` + `InMemorySessionService` — the engine that drives the loop and holds the session.
- `types` — Gemini's content/part types for messages.

▶ **Say:** "Notice what's *not* imported: no JSON-schema library, no loop code. ADK brings the runtime; we bring intent."

### The tool — just a function
```python
def search_news(topic: str) -> dict:
    """Return mock news headlines for a given topic.

    Args:
        topic: The subject to fetch headlines about.
    """
    ...
    return {"topic": topic, "headlines": headlines}
```
- A plain, typed function with a docstring. **No decorator.**

▶ **Say:** "This is Phase 1 live. I hand ADK a function; it reads the type hint and the docstring and generates the Gemini *function declaration* automatically. The function **is** the tool."

### The agent
```python
root_agent = LlmAgent(
    model="gemini-flash-latest",
    name="news_agent",
    description="Answers questions about current news for a topic.",
    instruction="When the user asks about a topic, call the search_news tool and summarize the headlines in 2-3 sentences.",
    tools=[search_news],
)
```
- `instruction` is the system prompt. `tools=[search_news]` is where the auto-wrap happens.

▶ **Say:** "Five fields, and we have a tool-using agent. No schema, no parser, no loop."

### Driving it
```python
async for event in runner.run_async(user_id=USER_ID, session_id=SESSION_ID, new_message=content):
    if event.is_final_response() and event.content and event.content.parts:
        final = event.content.parts[0].text.strip()
```
- ADK **streams events** — the model's thoughts, the tool call, the tool result — and we keep the one marked **final**.

▶ **Say:** "The whole loop — call model, run tool, call model again — happens inside `run_async`. We just read the events it emits."

### The pipeline
```python
news_pipeline = SequentialAgent(
    name="news_pipeline",
    sub_agents=[researcher, summarizer],
    description="Researches a topic, then summarizes it.",
)
```
- Two agents in series. They share the session, so the **summarizer sees the researcher's output**.

▶ **Say:** "Multi-step orchestration in a single object — no glue code between the two agents."

---

## Run it
```bash
python 01-google-adk/agent.py
```

## What you'll see (verified)
```
== Single LlmAgent ==
USER : What's the latest in AI?
AGENT: ...open-source models are rapidly closing the performance gap with proprietary
       frontier labs... on-device AI agents are now shipping in mainstream smartphones...
       regulators have published their first safety guidelines for agentic technology.

== SequentialAgent pipeline ==
AGENT: <a one-paragraph executive summary of the same headlines>
```
You'll also see a harmless `SequentialAgent is deprecated ... use Workflow` warning — it still works; it's just ADK 2.x signposting its newer graph API.

▶ **Say after:** "It chose to call our mock tool and summarized the result. We never wrote 'if the user mentions news, call search_news' — the model decided, from the instruction and the tool's description."

---

## Test / exercise
- **Edit a headline** in `search_news` and re-run — the answer changes. That proves the tool, not the model's memory, is driving the content.
- **Ask about a topic not in the mock dict** (e.g. "quantum") — watch it handle the empty case.
- **Stretch:** add a second tool (e.g. `get_stock(symbol)`) and ask a question that needs both.

▶ **Say (transition):** "That was ADK written by hand. Next: the *same* Google stack, but
scaffolded and driven by your coding agent — the Agents CLI."
