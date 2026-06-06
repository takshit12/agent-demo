# 01 · Google ADK

Google's **Agent Development Kit** — a code-first Python framework for building, evaluating, and
deploying agents (Gemini-native; deploys to Cloud Run / Vertex AI).

`agent.py` builds:
- a single `LlmAgent` with a custom function tool (`search_news`), run via `Runner` + `run_async`
- a `SequentialAgent` pipeline (researcher → summarizer)

## Run
```bash
pip install -r requirements.txt          # or use the repo-root venv
python agent.py                          # needs GOOGLE_API_KEY
```
Or with the ADK CLI (uses the exported `root_agent`): `adk run 01-google-adk` / `adk web 01-google-adk`.

## Notice
- A **custom tool is just a typed, docstring-ed function** — ADK auto-wraps it as a `FunctionTool`.
- The run loop is `Runner` + `InMemorySessionService` + `runner.run_async(...)`, keeping the event
  where `event.is_final_response()` is true.
- ADK 2.x note: `SequentialAgent` is deprecated (→ graph `Workflow`) but still works.

**Verified:** ✅ runs end-to-end on Gemini (`gemini-flash-latest`).
