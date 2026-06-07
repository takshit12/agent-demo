# Demo runbook — the live, interactive session

**One use case, six frameworks.** Every framework demos the **same thing**: a **research
assistant powered by live web search** (real Tavily `web_search`). You **type questions live**;
the room watches the agent reason, fire the `web_search` tool, and the traces land in LangSmith.
Each framework is driven through its **own built-in UI** — no custom UI was ever written.

Run commands from the **repo root with the venv active** unless a `cd` is shown. Memory-demo
persona is **"Alice"**.

> All commands below were **verified booting on 2026-06-07**: `adk web` serves `research_agent`;
> `langgraph dev` registers `langgraph_agent`, `deep_agent`, and `adk_research_agent`.

## 0 · Pre-flight (before the room fills)
```bash
source .venv/bin/activate
# one-time tooling (already installed): langgraph-cli[inmem] · deepagents-cli · deployments-wrap-sdk[google-adk]
# key check — pass the explicit '.env' path (find_dotenv() fails under `python -c`):
./.venv/bin/python -c "import os; from dotenv import load_dotenv; load_dotenv('.env'); [print(k, 'OK' if os.getenv(k) else 'MISSING') for k in ['OPENAI_API_KEY','GOOGLE_API_KEY','LANGSMITH_API_KEY','TAVILY_API_KEY']]"
```
Expected output (all four must say `OK`):
```
OPENAI_API_KEY OK
GOOGLE_API_KEY OK
LANGSMITH_API_KEY OK
TAVILY_API_KEY OK
```

## 1 · Google ADK in the browser (`adk web`)
```bash
adk web 01-google-adk --port 8765
```
Open **http://127.0.0.1:8765** → pick `research_agent` → **type live**: *"What are the most popular AI agent frameworks in 2026?"*
- **Show:** the chat answer, then expand the **Events** panel — the `web_search` tool call (live Tavily) + the model's reasoning.
- **Say:** "I never wrote a UI — `adk web` ships one. The agent is just `agent.py` exposing `root_agent`."
- Scaffolded project (02): `adk web 02-google-agents-cli/research-agent` — same research assistant, full project layout.

## 2 · LangGraph locally → LangGraph Studio (`langgraph dev`)
```bash
cd 03-langgraph && langgraph dev      # opens LangGraph Studio in the browser
```
Studio → the `langgraph_agent` graph → **type live**: *"What are the most popular AI agent frameworks in 2026?"*
- **Show:** the **graph view** — watch `call_model → tools → call_model` light up node by node as `web_search` fires.
- **Memory — send it as TWO SEPARATE messages in the SAME thread** (this is the part to get right): ① type *"My name is Alice and I'm researching LangGraph for my team."* → **Submit, wait for the reply**. ② type *"What's my name, and what am I researching?"* → it answers **Alice / LangGraph**, recalled from message ①. That's the **thread checkpointer**. Prove it's real: click **＋ New Thread**, ask *"What am I researching?"* → it won't know.
  - ⚠️ Don't put both sentences in one message (then there's no memory to test), and ignore Studio's **"Memory" tab** here — that panel shows the long-term **`Store`** (cross-thread), which *this* demo doesn't use, so it's empty by design. The `Store` is what **Deep Agents (§3)** fills with Alice's saved preferences.
- **Say:** "Same `graph` from `agent.py` — Studio is the visual debugger, for free."
- `Ctrl+C` to stop before the next demo (they share port 2024).

## 3 · Deep Agents locally → LangGraph Studio (`langgraph dev`)
```bash
cd 04-deepagents && langgraph dev
```
Studio → `deep_agent` → **type live**: *"Research and compare LangGraph, Google ADK, and Agno, and save a report."*
- **Show:** the `write_todos` plan, the **`researcher` subagent** firing as a `task`, **`report.md`** being written to the filesystem, and a final summary.
- **Say:** "This is the deepened signature — planning + subagents + a filesystem report + long-term memory (`Store`, cross-session recall) + a middleware stack + skills, plus an optional **Context Hub** (set `USE_CONTEXT_HUB` → a versioned LangSmith Hub repo)."
- **Non-interactive fallback:** `python agent.py` — runs a research pass, then a **fresh-thread memory-recall** run.
- `Ctrl+C` to stop before any other `langgraph dev` (shared port 2024).

## 4 · Agno via its AgentOS UI
```bash
cd 05-agno && python agent_os.py      # serves AgentOS API + UI on http://localhost:7777
```
Connect a browser at **https://os.agno.com** to this local server; chat the research assistant live.
- **Durable personalization:** tell it your name + a preference, **restart the process** (`Ctrl+C`, re-run), then ask again → it **still remembers** (SqliteDb on disk).
- **Non-interactive fallback:** `python agent.py`.

## 5 · LangSmith (observability + evaluation)
With **any** demo running, open **smith.langchain.com → project `agents-workshop`**:
- **Tracing:** every message you typed is a trace — open the **waterfall**, tokens, the `web_search` tool calls.
- **Evals:** `python 06-langsmith/evaluate_demo.py` → dataset **`research-agent-evals`**; open the experiment **compare** view for the scores.
- **Monitoring / feedback:** `python 06-langsmith/feedback_monitoring.py` → tags, `list_runs` filters, `create_feedback`.
- **Say:** "ADK, LangGraph, Deep Agents, and Agno all land in the **same** LangSmith project."

## 6 · Deploy to LangSmith (local server + real deploy)
**6a — Local 'deployment' (reliable):** every `langgraph dev` above already **is** a local
Agent Server (durable threads + an API) — the deployment runtime, on your laptop.

**6b — ADK on LangSmith** (ADK has no native LangSmith deploy — we wrapped it as a graph):
```bash
cd deploy/adk-on-langsmith && langgraph dev
```
Studio → `adk_research_agent` → type live; the ADK session/task state persists across turns on a thread (via `LangsmithSessionService`).

**6c — Real deploy** (if your LangSmith plan allows; provisions in a few minutes):
```bash
cd 03-langgraph            && langgraph deploy --name lg-demo
cd 04-deepagents           && langgraph deploy --name deepagent-demo
cd deploy/adk-on-langsmith && langgraph deploy --name adk-demo
```
Open **LangSmith → Deployments** → chat the hosted agent. If a deploy stalls, fall back to local `langgraph dev`.

---

## Cheat sheet

| Segment | Command | UI surface | Graph id |
|---|---|---|---|
| 1 · Google ADK | `adk web 01-google-adk --port 8765` | http://127.0.0.1:8765 | — |
| 2 · LangGraph | `cd 03-langgraph && langgraph dev` | LangGraph Studio | `langgraph_agent` |
| 3 · Deep Agents | `cd 04-deepagents && langgraph dev` | LangGraph Studio | `deep_agent` |
| 4 · Agno | `cd 05-agno && python agent_os.py` | os.agno.com | — |
| 5 · LangSmith | open `smith.langchain.com` → `agents-workshop` | LangSmith web | — |
| 6 · ADK → LangSmith | `cd deploy/adk-on-langsmith && langgraph dev` *(+ `langgraph deploy`)* | Studio + LangSmith | `adk_research_agent` |

> **One `langgraph dev` at a time** — they all bind port 2024; `Ctrl+C` before starting the next.
> The non-interactive `python <folder>/agent.py` runs still work as fallbacks / pre-flight warmers.
