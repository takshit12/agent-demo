# 04 · Deep Agents

LangChain's **batteries-included agent harness**: built-in planning (`write_todos`), a virtual
filesystem (`ls`/`read_file`/`write_file`/`edit_file`/`glob`/`grep`), and subagents (`task`) — you
bring a model, tools, and a system prompt. Model-agnostic; deploys to LangSmith or self-hosts.

This folder is also the **convention-based project layout**:
```
04-deepagents/
├── agent.py          # create_deep_agent(...)
├── AGENTS.md         # system prompt
├── deepagents.toml   # deploy config:  [agent] name + model
└── skills/concise-email/SKILL.md
```
`agent.py` is a credential-free adaptation of the official
[`email_agent`](https://github.com/langchain-samples/deepagents-with-langsmith) (mock `send_email`).

## Run
```bash
pip install -r requirements.txt
python agent.py                          # needs OPENAI_API_KEY
```

## Notice
- The real sample gates sending behind **human approval**: `interrupt_on={"send_email": True}`.
- Cross-session memory routes `/memories/` to a `StoreBackend` (see the repo notebook, cell S4.3).
- Deploy with `deepagents-cli` (`uv tool install deepagents-cli && deepagents deploy`), which
  reads `deepagents.toml` + `AGENTS.md`.

**Verified:** ✅ the agent plans, drafts, and calls `send_email` on `gpt-4o-mini`.
