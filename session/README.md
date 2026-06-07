# Session scripts — read-aloud teaching guide

A presenter's script for the workshop. Two kinds of document:

**Concept docs (no code — read these out to frame each idea):**
- [`00-concepts-no-code.md`](00-concepts-no-code.md) — what an agent loop really is; how **tool-calling** and **memory** are abstracted away so you never build them from scratch; the **Deep Agents** production-grade deep-dive; why **Agno** and **Google** are the fastest to stand up.
- [`07-deployment-no-code.md`](07-deployment-no-code.md) — how each framework deploys, and how all five stream into **LangSmith**.

**Line-by-line teaching scripts (code + run command + testing + what-to-say), one per folder:**
- [`01-google-adk.md`](01-google-adk.md) · [`02-google-agents-cli.md`](02-google-agents-cli.md) · [`03-langgraph.md`](03-langgraph.md) · [`04-deepagents.md`](04-deepagents.md) · [`05-agno.md`](05-agno.md) · [`06-langsmith.md`](06-langsmith.md)

Each script maps to the matching top-level folder (`01-google-adk/` … `06-langsmith/`).

## How to run the session

1. Activate the venv and fill `.env` (see the root `README.md`).
2. For each framework: **read the concept framing → walk the code from the script → run the command live → react to the real output → set the exercise.**
3. Suggested order = folder order (01 → 06). Budget ~3 hours.

## Verified

Every run command and its output in these scripts was executed on **2026-06-07** against the
installed packages — `deepagents 0.6.8`, `langgraph 1.2.4`, `langgraph-prebuilt 1.1.0`,
`google-adk 2.2.0`, `agno 2.6.12`, `langsmith 0.8.9`. The technical claims in the concept docs
are grounded in the **installed package source** (the actual code that runs) plus official docs,
cited at the bottom of each concept doc.
