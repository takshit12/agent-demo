# 02 · Google Agents CLI — teaching script

**Folder:** `02-google-agents-cli/` · **Scaffold:** `02-google-agents-cli/research-agent/` · **Needs:** `GOOGLE_API_KEY` (+ `npx`/Node for `setup`)

▶ **Say (open):** "The Agents CLI is *not* a coding agent. It's a CLI plus a skills pack that
makes **your** coding agent — Claude Code, Gemini CLI, Codex — an expert at building, evaluating,
and deploying ADK agents. You stay in plain English; it runs the lifecycle."

---

## The workflow, command by command

### 1. Install the skills into your coding agent
```bash
uvx google-agents-cli setup
```
- Detects your installed coding agents and installs ADK "skills" into them (needs `npx`/Node).

▶ **Say:** "After this, I can tell my coding agent 'build me a research agent' and it knows the ADK commands to run. This is the one global step — I'll describe it rather than reinstall live."

### 2. Scaffold a whole project — not a snippet
```bash
agents-cli create research-agent --prototype --yes
```
- Generates a **full project**: `app/agent.py`, a test suite, an **eval** harness, a `Dockerfile`, and deploy config. `--prototype` skips CI/CD + Terraform; `--yes` takes defaults (the `adk` template).

▶ **Say (verified gotcha):** "One real lesson from prepping this: `-a <template>` wants a
template from its list — I guessed `chat_agent` and it errored. Omit `-a` with `--yes` and it
defaults to the `adk` template. The point: the CLI *scaffolds*, it doesn't hand you a toy file."

### 3. Talk to it locally
```bash
cd research-agent && agents-cli install
agents-cli run "Summarize today's AI news"     # one-shot
agents-cli playground                          # or: adk web  -> a local chat + trace UI
```
▶ **Say:** "`adk web` is a free, instant UI to chat with the agent and watch every step — no UI code."

### 4. Evals and deploy
```bash
agents-cli eval generate && agents-cli eval grade
agents-cli scaffold enhance --deployment-target cloud_run
agents-cli deploy
```
▶ **Say:** "Generate eval cases, grade them, then deploy — the CLI carries you from idea to a hosted agent."

---

## What the scaffold actually generated (walk `research-agent/app/agent.py`)

```python
from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models import Gemini

root_agent = Agent(
    name="root_agent",
    model=Gemini(model="gemini-flash-latest", retry_options=types.HttpRetryOptions(attempts=3)),
    instruction="You are a helpful AI assistant...",
    tools=[get_weather, get_current_time],
)
app = App(root_agent=root_agent, name="app")
```
- Note the **production touches the CLI adds for free**: `retry_options` (automatic retries), the `App` wrapper, a `Dockerfile`, and a `tests/eval/` folder — all generated.

▶ **Say (verified edit):** "The default template targets **Vertex AI** — it calls
`google.auth.default()` for a GCP project. Attendees only have an AI Studio key, so I patched
`app/agent.py` to set `GOOGLE_GENAI_USE_VERTEXAI=False` and use the API key. One line; the
header comment explains how to restore Vertex. That patch is the difference between 'needs a GCP
project' and 'runs on your laptop right now.'"

---

## Run it (the patched scaffold)
```bash
python -c "import importlib.util as u; s=u.spec_from_file_location('a','02-google-agents-cli/research-agent/app/agent.py'); m=u.module_from_spec(s); s.loader.exec_module(m); print(m.root_agent.name, '->', m.root_agent.model.model)"
```

## What you'll see (verified)
```
root_agent -> gemini-flash-latest
```
▶ **Say after:** "It builds on our key. In a real session I'd run `adk web 02-google-agents-cli/research-agent` and chat with it in the browser."

---

## Test / exercise
- Open `research-agent/tests/eval/` — read the generated eval dataset; that's the eval harness you'd otherwise write by hand.
- Run `agents-cli create --help` and note the templates: `adk`, `adk_ts`, `adk_live`, `adk_a2a`, `agentic_rag`.

▶ **Say (transition):** "Google gives you the fastest path to a *project*. Now we go the other
direction — maximum control over the loop itself — with LangGraph."
