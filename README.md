# Building AI Agents — a hands-on, per-framework workshop

**One agent, six frameworks.** Every folder builds the *same* use case — a **research assistant
powered by live web search** ([Tavily](https://tavily.com)) — and then takes one step further with
that framework's signature capability. You watch the same idea climb a ladder of power, so the
*framework differences* are the only variable.

Built for a 3-hour workshop (Bengaluru, software-engineering audience), but designed to clone and
explore folder-by-folder. **Every folder's agent was run end-to-end and verified** (2026-06-07).

## The signature ladder

| # | Folder | Framework | Signature — "one step further" | Model | Key |
|---|--------|-----------|--------------------------------|-------|-----|
| 1 | [`01-google-adk/`](01-google-adk/) | Google ADK | `LlmAgent` + `web_search`, **plus a `Workflow`** (researcher → summarizer) | `gemini-flash-latest` | `GOOGLE_API_KEY` · `TAVILY_API_KEY` |
| 2 | [`02-google-agents-cli/`](02-google-agents-cli/) | Google Agents CLI | the **scaffolded-project** version of the same research agent | `gemini-flash-latest` | `GOOGLE_API_KEY` · `TAVILY_API_KEY` |
| 3 | [`03-langgraph/`](03-langgraph/) | LangGraph | research agent as a **graph** + **MEMORY** (checkpointer remembers across turns) | `gpt-4o-mini` | `OPENAI_API_KEY` · `TAVILY_API_KEY` |
| 4 | [`04-deepagents/`](04-deepagents/) | Deep Agents | **deep** research: plans (`write_todos`) + **subagents** + writes `report.md` | `gpt-4o-mini` | `OPENAI_API_KEY` · `TAVILY_API_KEY` |
| 5 | [`05-agno/`](05-agno/) | Agno | research assistant + **durable cross-session personalization** (SqliteDb + user memories) | `gpt-4o-mini` | `OPENAI_API_KEY` · `TAVILY_API_KEY` |
| 6 | [`06-langsmith/`](06-langsmith/) | LangSmith | **trace + evaluate** the research agent (framework-agnostic) | `gpt-4o-mini` | `LANGSMITH_API_KEY` (+ OpenAI, Tavily) |

Plus: [`deploy/adk-on-langsmith/`](deploy/adk-on-langsmith/) — the ADK research agent **wrapped +
deployable to LangSmith** (graph id `adk_research_agent`) · [`references/`](references/) — verified
API notes per framework · [`diagrams/`](diagrams/) — the visual deep-dive · [`notebooks/`](notebooks/)
— the all-in-one workshop notebook (optional bonus).

## Setup (fresh clone — follow exactly)

```bash
# 1. Clone, and cd IN (it clones into ./agent-demo/ — every next command runs from there)
git clone https://github.com/takshit12/agent-demo.git && cd agent-demo

# 2. Secrets — copy the template and fill in the FOUR required keys
cp .env.example .env
#   then edit .env and set: OPENAI_API_KEY, GOOGLE_API_KEY, LANGSMITH_API_KEY, TAVILY_API_KEY

# 3. Create the venv and install everything (Python 3.11+; uv is the package manager)
uv venv --python 3.11 .venv
source .venv/bin/activate                 # activate so `python` / CLIs resolve to the venv
uv pip install -r requirements.txt        # installs deps for ALL six folders at once
#   (no uv? python3.11 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt)
```

Every `agent.py` calls `load_dotenv()` itself and reads the **repo-root `.env`**, so once the four
keys are set, the keys are picked up automatically from any folder.

### Smoke-test one demo

With the venv active, run the simplest agent end-to-end (live web search via Tavily):

```bash
python 03-langgraph/agent.py
```

You should see three research answers print (hand-built graph, prebuilt `create_agent`, and a
memory demo that recalls "Alice" across two turns). That confirms your `.env` keys work.

## Run any framework

| Folder | Run command | Example research prompt |
|--------|-------------|-------------------------|
| `01-google-adk` | `python 01-google-adk/research_agent/agent.py` | *"What are the most popular AI agent frameworks in 2026?"* |
| `02-google-agents-cli` | `adk web 02-google-agents-cli/research-agent` *(or `agents-cli playground`)* | *"What's new in retrieval-augmented generation this year?"* |
| `03-langgraph` | `python 03-langgraph/agent.py` | *"What is the latest stable Python version?"* |
| `04-deepagents` | `python 04-deepagents/agent.py` | *"Compare LangGraph, Google ADK, and Agno, and save a report."* |
| `05-agno` | `python 05-agno/agent.py` | *"Look up what Agno is and give me the gist (short bullets)."* |
| `06-langsmith` | `python 06-langsmith/trace_demo.py` | *"What are the most popular AI agent frameworks in 2026?"* |
| `deploy/adk-on-langsmith` | `cd deploy/adk-on-langsmith && langgraph dev` | *"Summarize the latest in open-source LLMs."* |

> The **live, interactive** flow (each agent driven through its framework's own browser UI —
> `adk web`, `langgraph dev` / Studio, AgentOS) is scripted in **[`DEMO_RUNBOOK.md`](DEMO_RUNBOOK.md)**.
> The read-aloud teaching script is **[`session/SESSION.md`](session/SESSION.md)**.

## API keys

| Key | Used by | Get it |
|-----|---------|--------|
| `OPENAI_API_KEY` | LangGraph, Deep Agents, Agno, LangSmith | https://platform.openai.com/api-keys |
| `GOOGLE_API_KEY` | Google ADK, Agents CLI (mirrored to `GEMINI_API_KEY`) | https://aistudio.google.com/api-keys |
| `LANGSMITH_API_KEY` | LangSmith tracing / evals / deploy | https://smith.langchain.com → Settings → API Keys |
| `TAVILY_API_KEY` | the shared `web_search` tool — **every** folder's research agent | https://app.tavily.com |

Models: **`gpt-4o-mini`** (OpenAI) and **`gemini-flash-latest`** (Google) — small/cheap by design.

## What's verified

All folders were executed end-to-end on **2026-06-07** against a real Tavily `web_search`:
- **ADK** — Gemini agent + `Workflow` pipeline returned real, cited answers
- **Agents CLI** — `agents-cli` 0.3.0 scaffolded a project; the patched research agent builds on an AI Studio key
- **LangGraph** — StateGraph + prebuilt + memory; the memory demo recalled the user across turns
- **Deep Agents** — planned with `write_todos`, delegated to a researcher subagent, wrote `report.md`
- **Agno** — Turn 2 web-searched *and* recalled Turn 1's stated preference from SqliteDb (durable)
- **LangSmith** — traces, a research dataset, and graded experiments landed in project `agents-workshop`

See [`INSTRUCTOR_NOTES.md`](INSTRUCTOR_NOTES.md) for framing, timing, and failure recovery.
