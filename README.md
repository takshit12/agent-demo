# Building AI Agents — a hands-on, per-framework repo

Six self-contained, **runnable** agent folders + LangSmith for observability and deployment.
Built for a 3-hour workshop (Bengaluru, software-engineering audience), but designed to clone and
explore folder-by-folder. **Every folder's agent was run end-to-end and verified** (June 2026).

## The folders (suggested order)

| # | Folder | Framework | What it shows | Needs |
|---|--------|-----------|---------------|-------|
| 1 | [`01-google-adk/`](01-google-adk/) | Google ADK | `LlmAgent` + custom tool + `Runner`; `SequentialAgent` pipeline | `GOOGLE_API_KEY` |
| 2 | [`02-google-agents-cli/`](02-google-agents-cli/) | Google Agents CLI | the CLI lifecycle + a scaffolded `research-agent/` | `GOOGLE_API_KEY` |
| 3 | [`03-langgraph/`](03-langgraph/) | LangGraph | ReAct three ways: StateGraph, prebuilt, memory | `OPENAI_API_KEY` |
| 4 | [`04-deepagents/`](04-deepagents/) | Deep Agents | batteries-included harness + convention layout | `OPENAI_API_KEY` |
| 5 | [`05-agno/`](05-agno/) | Agno | "Agent OS": session storage + memory + a tool | `OPENAI_API_KEY` |
| 6 | [`06-langsmith/`](06-langsmith/) | LangSmith | trace, evaluate, monitor, **deploy** | `LANGSMITH_API_KEY` (+ OpenAI) |

Plus: [`references/`](references/) — verified API notes per framework · [`notebooks/`](notebooks/) —
the all-in-one workshop notebook (optional bonus).

## Setup (once)

```bash
# Python 3.11+ required
uv venv --python 3.11 .venv && source .venv/bin/activate
uv pip install -r requirements.txt            # everything, for all six folders
# (or: python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt)

cp .env.example .env        # then add OPENAI_API_KEY, GOOGLE_API_KEY, LANGSMITH_API_KEY
```

Each folder also has its own `requirements.txt` if you want to install just that one.

## Run any folder

```bash
python 01-google-adk/agent.py
python 03-langgraph/agent.py
python 04-deepagents/agent.py
python 05-agno/agent.py
python 06-langsmith/trace_demo.py
```

Every `agent.py` calls `load_dotenv()` itself, so keys from `.env` are picked up automatically.

## API keys

| Key | Used by | Get it |
|-----|---------|--------|
| `OPENAI_API_KEY` | LangGraph, Deep Agents, Agno, LangSmith | https://platform.openai.com/api-keys |
| `GOOGLE_API_KEY` | Google ADK, Agents CLI | https://aistudio.google.com/api-keys |
| `LANGSMITH_API_KEY` | LangSmith tracing / evals | https://smith.langchain.com → Settings → API Keys |

Models: **`gpt-4o-mini`** (OpenAI) and **`gemini-flash-latest`** (Google) — small/cheap by design.

## What's verified

All six folders were executed end-to-end on **2026-06-07**:
- **ADK** — Gemini agent + `SequentialAgent` pipeline returned real answers
- **Agents CLI** — `agents-cli` 0.3.0 scaffolded a project; the patched agent builds on an AI Studio key
- **LangGraph** — StateGraph + prebuilt + memory; the memory demo recalled "Bengaluru" across turns
- **Deep Agents** — planned → drafted → called `send_email`
- **Agno** — Turn 2 called the tool using a fact remembered from Turn 1 (session storage)
- **LangSmith** — 20+ traces, a dataset, and graded experiments landed in project `agents-workshop`

See [`INSTRUCTOR_NOTES.md`](INSTRUCTOR_NOTES.md) for framing, timing, and failure recovery.
