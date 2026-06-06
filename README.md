# Building AI Agents — 3-Hour Workshop

A hands-on, follow-along workshop for software engineers. You will build agents with
**Google ADK**, **LangGraph**, and **Deep Agents**, see **Agno's** Agent OS model, and
instrument, evaluate, and monitor everything with **LangSmith**.

## Prerequisites

- **Python 3.11+**
- **uv** (recommended) or **pip** — [install uv](https://docs.astral.sh/uv/getting-started/installation/)
- Jupyter — `pip install jupyterlab ipykernel` (the Setup step below installs it)
- Three API keys:

  | Key | Used by | Where to get it |
  |-----|---------|-----------------|
  | `OPENAI_API_KEY` | LangGraph, Deep Agents, LangSmith evals | https://platform.openai.com/api-keys |
  | `LANGSMITH_API_KEY` | Tracing, datasets, evaluations | https://smith.langchain.com (Settings → API Keys) |
  | `GOOGLE_API_KEY` | Google ADK / Gemini | https://aistudio.google.com/api-keys |

  > The notebook mirrors `GOOGLE_API_KEY` into `GEMINI_API_KEY` automatically, since
  > `google-adk` / `google-genai` read either name.

## Setup

```bash
# 1. Create and activate a virtual environment
python -m venv .venv && source .venv/bin/activate     # macOS / Linux
# (Windows: use WSL 2 — google-agents-cli does not officially support native Windows)

# 2. Install dependencies (+ Jupyter)
pip install -r requirements.txt jupyterlab ipykernel
# or, with uv (what this repo was verified with — resolves cleanly on Python 3.11):
# uv venv --python 3.11 .venv && source .venv/bin/activate
# uv pip install -r requirements.txt jupyterlab ipykernel
# python -m ipykernel install --user --name agents-workshop --display-name "Python (agents-workshop)"

# 3. Provide your API keys: copy the template and fill it in
cp .env.example .env
#   then edit .env   (OPENAI_API_KEY=…  LANGSMITH_API_KEY=…  GOOGLE_API_KEY=…)
# ...or just export them in your shell instead of using .env:
# export OPENAI_API_KEY=… LANGSMITH_API_KEY=… GOOGLE_API_KEY=…

# 4. Launch the notebook
jupyter notebook agents_workshop.ipynb
```

The notebook's first cell runs `%pip install` for all packages, and the second cell
prints `✓ KEY set` / `✗ KEY missing` for each required key — run those two first.

## Session Outline

| Seg | Topic                                           | Time   |
|-----|-------------------------------------------------|--------|
| 1   | Agentic Architecture Taxonomy                   | 25 min |
| 2   | Google Agents CLI & ADK                         | 25 min |
| —   | BREAK                                           | 15 min |
| 3   | LangGraph — graph-native agents                 | 30 min |
| 4   | Deep Agents by LangChain                        | 25 min |
| 5   | Agno — Agent OS concepts + visual builder demo  | 10 min |
| 6   | LangSmith deep dive (traces, evals, monitoring) | 50 min |

## Following Along

- **Launch:** `jupyter notebook agents_workshop.ipynb`, then run cells top-to-bottom.
  Always run **Cell 1** (installs) and **Cell 2** (env check) first.
- **If a cell fails:**
  - *Import errors right after installing* → restart the kernel, then re-run from Cell 2.
  - *Rate limit / quota* → wait a few seconds and re-run that cell; the instructor may
    show a pre-run output instead.
  - *Auth errors* → re-check Cell 2 shows `✓` for the key that segment needs.
- **LangSmith UI:** https://smith.langchain.com
- **Finding your traces:** runs land in the project **`agents-workshop`**. Open that
  project to see the waterfall view, latencies, token counts, and messages. In
  Segment 6 you tag runs and can filter them with `has(tags, "workshop")` (or your name).

## Repo Structure

```
agent-demo/
├── agents_workshop.ipynb   # the workshop notebook (6 segments, runs top-to-bottom)
├── requirements.txt        # all deps, >=-pinned, verified against PyPI (June 2026)
├── .env.example            # copy to .env and add your 3 API keys
├── README.md               # this file
├── INSTRUCTOR_NOTES.md     # private instructor cheat sheet (framing, timing, recovery)
├── examples/               # standalone runnable agents that back the segments
│   ├── adk_news_agent/         # Seg 2 — Google ADK: LlmAgent + tool + SequentialAgent
│   ├── deepagents_email_agent/ # Seg 4 — Deep Agents convention layout + mock send_email
│   └── fleet_export_template/  # Seg 4 — Fleet "export to code" template (reference copy)
└── references/             # verified, offline API notes distilled from the primary sources
```

Each folder under `examples/` and `references/` has its own README / index.

## Reference Links (verified June 2026)

- **Google Agents CLI — quickstart:** https://google.github.io/agents-cli/guide/quickstart-tutorial/
- **Google ADK — agents:** https://adk.dev/agents/
- **Google ADK — function tools:** https://adk.dev/tools-custom/function-tools/
- **LangGraph — workflows & agents:** https://docs.langchain.com/oss/python/langgraph/workflows-agents
- **LangGraph — add memory (persistence):** https://docs.langchain.com/oss/python/langgraph/add-memory
- **Deep Agents — overview:** https://docs.langchain.com/oss/python/deepagents/overview
- **Deep Agents — memory:** https://docs.langchain.com/oss/python/deepagents/memory
- **Deep Agents — comparison:** https://docs.langchain.com/oss/python/deepagents/comparison
- **Deep Agents email sample:** https://github.com/langchain-samples/deepagents-with-langsmith
- **Fleet — export to code:** https://docs.langchain.com/langsmith/fleet/code
- **Fleet export template:** https://github.com/langchain-ai/fleet-deepagents-export
- **LangSmith — evaluate an LLM application:** https://docs.langchain.com/langsmith/evaluate-llm-application
- **Agno — introduction:** https://docs.agno.com/introduction

> Older `langchain-ai.github.io/langgraph/...` and `docs.smith.langchain.com/...` URLs now
> redirect to `docs.langchain.com`. Full verified API notes are in [`references/`](references/).
