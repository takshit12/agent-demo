# 02 · Google Agents CLI

`agents-cli` is **not a coding agent** — it's a CLI + skills package that makes *your* coding
agent (Claude Code, Gemini CLI, Codex) an expert at building / evaluating / deploying ADK agents.

## The workflow (run in a terminal)
```bash
uvx google-agents-cli setup                          # install CLI + skills into your coding agent
agents-cli create research-agent --prototype --yes   # scaffold (this folder's research-agent/)
cd research-agent && agents-cli install
agents-cli run "Summarize today's AI news"           # smoke test
agents-cli eval generate && agents-cli eval grade    # evals
agents-cli scaffold enhance --deployment-target cloud_run && agents-cli deploy
```
(The docs' worked example is a "caveman compressor"; we use a research/news agent — same flow.)

## research-agent/
A real project scaffolded by `agents-cli create … --prototype` (template `adk`). It generates
`app/agent.py` (an `Agent` + `App` built on `Gemini(...)`), `pyproject.toml`, `tests/eval/`,
a `Dockerfile`, and `GEMINI.md`.

> One workshop edit: the template defaults to **Vertex AI**; `app/agent.py` here is patched to run
> on an **AI Studio `GOOGLE_API_KEY`** (`GOOGLE_GENAI_USE_VERTEXAI=False`). Restore the
> `google.auth.default()` block to use Vertex / GCP.

Note: `agents-cli setup` needs `npx` (Node) and installs skills **globally** into your coding
agents — run it yourself when you want the live Layer-A demo.

**Verified:** ✅ `agents-cli` 0.3.0 scaffolds; the patched agent builds on an AI Studio key.
