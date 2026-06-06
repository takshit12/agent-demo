# Examples — runnable & reference agents

Small, self-contained agents that back the notebook segments. Each folder has its own
README. Set your keys first (`cp ../.env.example ../.env` and fill it in, or `export` them).

| Folder | Segment | What it shows | Runnable? |
|--------|---------|---------------|-----------|
| [`adk_news_agent/`](adk_news_agent/) | 2 — Google ADK | `LlmAgent` + a custom function tool + `Runner`/`run_async`; a `SequentialAgent` pipeline | Yes — `python agent.py` (needs `GOOGLE_API_KEY`) |
| [`deepagents_email_agent/`](deepagents_email_agent/) | 4 — Deep Agents | Convention layout (`agent.py` + `AGENTS.md` + `deepagents.toml` + `skills/`); mock `send_email`; `interrupt_on` HITL shown | Yes — `python agent.py` (needs `OPENAI_API_KEY`) |
| [`fleet_export_template/`](fleet_export_template/) | 4 — Fleet → code | Reference copy of the LangSmith Fleet export template (`agent.py`, `cli.py`, `Makefile`, `fleet/`) | Reference — drop a real Fleet `.zip` into `fleet/`, then `make setup && make run` |

> `deepagents_email_agent/` and `fleet_export_template/` are adapted from public,
> MIT-licensed LangChain samples; each folder's README links the upstream source.
