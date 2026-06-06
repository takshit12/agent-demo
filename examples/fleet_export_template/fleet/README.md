# Drop your Fleet export here

Unzip a LangSmith Fleet export into this directory:

```bash
unzip path/to/my-export.zip -d fleet/
```

A Fleet export contains:

- `AGENTS.md` — system prompt
- `config.json` — model configuration and workspace metadata
- `tools.json` — MCP server connections
- `subagents/` (optional) — subagent definitions
- `skills/` (optional) — skill instructions

The three `LANGSMITH_*_ID` values for your `.env` live in `config.json` under `metadata`
(`tenant_id`, `organization_id`, `ls_user_id`).
