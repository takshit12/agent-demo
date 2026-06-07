# Google ADK & Agents CLI — verified notes

Sources: [adk.dev/agents](https://adk.dev/agents/) ·
[adk.dev function tools](https://adk.dev/tools-custom/function-tools/) ·
[google.github.io/agents-cli quickstart](https://google.github.io/agents-cli/guide/quickstart-tutorial/) ·
PyPI. Verified 2026-06-07.

> ADK docs at `google.github.io/adk-docs/` **301-redirect to `adk.dev`**.

## Packages (real, on PyPI)

- **`google-adk`** — latest **2.2.0** (Jun 4 2026). `pip install google-adk`. Repo `github.com/google/adk-python`.
- **`google-agents-cli`** — latest **0.3.0** (Jun 1 2026). Console script: `agents-cli`. Canonical install `uvx google-agents-cli setup`.

## Agents CLI — what it is

> "The CLI and skills that turn any coding assistant into an expert at creating, evaluating, and deploying AI agents on Google Cloud."

It is **not** a coding agent — `setup` installs **7 skills** into your coding agent (Gemini CLI, Claude Code, Codex). You drive it with natural language; it runs the CLI.

### Lifecycle commands (verbatim)

```bash
uvx google-agents-cli setup                                   # install CLI + skills
agents-cli create research-agent --prototype --yes            # scaffold
cd research-agent && agents-cli install                       # install deps
agents-cli run "Research the latest on AI agent frameworks"   # smoke test
agents-cli eval generate                                      # create eval dataset
agents-cli eval grade                                         # grade
agents-cli scaffold enhance --deployment-target cloud_run     # add deploy scaffolding
agents-cli deploy                                             # deploy
```

The CLI's own quickstart uses a throwaway sample agent; the workshop swaps in the
shared **research assistant** (an `LlmAgent` + a real Tavily `web_search` tool) and
drives the same scaffold → install → run → eval → deploy flow with natural language.

## ADK Python API

```python
from google.adk import Workflow                   # ADK 2.x graph engine (replaces SequentialAgent)
from google.adk.agents import LlmAgent            # `Agent` is an alias, used interchangeably
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
```

- **`LlmAgent`** params: `model` (req), `name` (req), `description`, `instruction`, `tools`, `output_key`, `input_schema`, `output_schema`, `planner`, `code_executor`, … Model strings seen: `"gemini-flash-latest"`, `"gemini-2.5-flash"`.
- **Custom tool = a plain typed, docstring-ed function.** Docs: *"When you assign a function to an agent's `tools` list, the framework automatically wraps it as a `FunctionTool`."* No decorator needed.
- **`Workflow(name=, description=, edges=[("START", a, b)])`** — ADK 2.x's graph execution engine; a 3+ element edge tuple `("START", a, b)` wires an unconditional sequential chain (START → a → b), replacing the older 1.x `SequentialAgent`. (`ParallelAgent` / `LoopAgent` exist too.)
- **Run loop:** build a `Runner(agent=, app_name=, session_service=)`, `await session_service.create_session(...)`, iterate `runner.run_async(user_id=, session_id=, new_message=content)`, keep events where `event.is_final_response()`.

## How the workshop uses this — the research assistant

The shared use case: a research assistant built as an `LlmAgent` (model
`gemini-flash-latest`) with a single custom tool — a real Tavily `web_search`
function. ADK's signature, one step further: beyond the single tool-calling agent,
the demo also wires a **`research_pipeline` `Workflow`** (a `researcher` agent →
a `summarizer` agent) using a 3-element edge tuple `("START", researcher, summarizer)`
to run them as an unconditional sequential chain. Same web-search tool, now
orchestrated by ADK's graph engine.

The scaffolded-project version (`02-google-agents-cli`) is the same research agent
expressed as an `App` + `root_agent` produced by the `agents-cli` scaffold.

The ADK research agent also ships **deployed**: `deploy/adk-on-langsmith/agent.py`
wraps the ADK `Runner` (via third-party `saf_sdk.adk.wrap` + `LangsmithSessionService`)
into a LangGraph graph (id **`adk_research_agent`**) servable by `langgraph dev` /
`langgraph deploy`.

## Honesty flags

- **ADK 2.0 is a breaking release.** Pin a version (`google-adk>=2,<3`) and test imports live. A graph-based `Workflow(edges=...)` API also exists in 2.x alongside the 1.x workflow agents.
- **`InMemoryRunner`** (a name some tutorials use) was **not** confirmed on the pages checked — the docs use `Runner` + `InMemorySessionService`.
- Exact import paths for `ParallelAgent` / `LoopAgent` were referenced but not quoted verbatim — verify before teaching them.
- The deploy path (`deploy/adk-on-langsmith/`, graph id `adk_research_agent`) uses
  third-party `saf_sdk.adk` (`LangsmithSessionService`, `wrap`) — **not** core ADK.
