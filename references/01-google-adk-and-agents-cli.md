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
agents-cli create caveman-agent --prototype --yes             # scaffold
cd caveman-agent && agents-cli install                        # install deps
agents-cli run "Please help me understand the deployment options"   # smoke test
agents-cli eval generate                                      # create eval dataset
agents-cli eval grade                                         # grade
agents-cli scaffold enhance --deployment-target cloud_run     # add deploy scaffolding
agents-cli deploy                                             # deploy
```

The **"caveman compressor"** quickstart is genuine (e.g. `"I would like to deploy the application to production"` → `"Me deploy. Production. Now."`). The workshop uses a research/news agent with the same flow.

## ADK Python API

```python
from google.adk.agents import LlmAgent            # `Agent` is an alias, used interchangeably
from google.adk.agents.sequential_agent import SequentialAgent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
```

- **`LlmAgent`** params: `model` (req), `name` (req), `description`, `instruction`, `tools`, `output_key`, `input_schema`, `output_schema`, `planner`, `code_executor`, … Model strings seen: `"gemini-flash-latest"`, `"gemini-2.5-flash"`.
- **Custom tool = a plain typed, docstring-ed function.** Docs: *"When you assign a function to an agent's `tools` list, the framework automatically wraps it as a `FunctionTool`."* No decorator needed.
- **`SequentialAgent(name=, sub_agents=[...], description=)`** — runs sub-agents in order. (`ParallelAgent` / `LoopAgent` exist too.)
- **Run loop:** build a `Runner(agent=, app_name=, session_service=)`, `await session_service.create_session(...)`, iterate `runner.run_async(user_id=, session_id=, new_message=content)`, keep events where `event.is_final_response()`.

A full runnable copy is in [`../examples/adk_news_agent/agent.py`](../examples/adk_news_agent/agent.py).

## Honesty flags

- **ADK 2.0 is a breaking release.** Pin a version (`google-adk>=2,<3`) and test imports live. A graph-based `Workflow(edges=...)` API also exists in 2.x alongside the 1.x workflow agents.
- **`InMemoryRunner`** (a name some tutorials use) was **not** confirmed on the pages checked — the docs use `Runner` + `InMemorySessionService`.
- Exact import paths for `ParallelAgent` / `LoopAgent` were referenced but not quoted verbatim — verify before teaching them.
- `langchain-samples/adk-deployment-demo` exists but uses third-party `saf_sdk.adk` (`LangsmithSessionService`, `wrap`) — **not** core ADK.
