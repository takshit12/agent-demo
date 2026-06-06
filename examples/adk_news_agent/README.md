# ADK news agent (Segment 2, Layer B)

A minimal Google ADK agent: one `LlmAgent` with a custom function tool (`search_news`),
plus a `SequentialAgent` pipeline (researcher → summarizer). APIs verified against
[adk.dev/agents](https://adk.dev/agents/) and
[adk.dev function tools](https://adk.dev/tools-custom/function-tools/).

## Run

```bash
export GOOGLE_API_KEY=...          # https://aistudio.google.com/api-keys
pip install google-adk google-genai
python agent.py
```

Or with the ADK CLI (uses the exported `root_agent`):

```bash
adk run examples/adk_news_agent     # terminal
adk web examples/adk_news_agent     # browser dev UI
```

## What to notice

- A **custom tool is just a typed, docstring-ed function** — ADK auto-wraps it as a `FunctionTool`.
- The agent is driven by a `Runner` + `InMemorySessionService`; you iterate
  `runner.run_async(...)` and keep the event where `event.is_final_response()` is true.
- `SequentialAgent` runs its `sub_agents` in order, passing the conversation forward.

> ADK 2.x is a breaking release — pin a version (`pip install "google-adk>=2,<3"`) and run
> the imports once before relying on them live.
