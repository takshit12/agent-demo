# Deep Agents email agent (Segment 4)

A credential-free adaptation of the official, MIT-licensed
[`email_agent`](https://github.com/langchain-samples/deepagents-with-langsmith/blob/main/agents/email_agent/agent.py).
`send_email` is a **mock** (it prints instead of sending), so it runs with only `OPENAI_API_KEY`.

This folder doubles as the **convention-based project layout** from Segment 4:

```
deepagents_email_agent/
├── agent.py          # create_deep_agent(...)
├── AGENTS.md         # system prompt
├── deepagents.toml   # deploy config:  [agent] name + model
└── skills/
    └── concise-email/
        └── SKILL.md
```

## Run

```bash
export OPENAI_API_KEY=...
pip install deepagents langchain-openai
python agent.py
```

## Production notes

- The real sample gates sending behind **human approval**: `interrupt_on={"send_email": True}`
  makes the runtime pause for approve/reject before `send_email` runs.
- It routes `/memories/` to a `ContextHubBackend` (LangChain Context Hub) for durable,
  cross-session memory; here we keep it simple and in-memory.
- Deploy with `deepagents-cli` (`uv tool install deepagents-cli && deepagents deploy`),
  which reads `deepagents.toml` + `AGENTS.md`.
