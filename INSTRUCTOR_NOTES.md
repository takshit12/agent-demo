# INSTRUCTOR NOTES — Building AI Agents (3-Hour Workshop)

Private cheat sheet. Not for attendees. Total content time: 155 min + 15 min break = ~2h50m.

> **This repo is per-framework folders** (`01-google-adk` … `06-langsmith`), each a standalone,
> runnable agent. The all-in-one notebook is parked in [`notebooks/`](notebooks/) as an optional
> bonus. Segment N below maps to folder `0N`.
>
> **Pre-flight (do before the room fills):**
> ```bash
> source .venv/bin/activate          # Python 3.11 venv, all deps installed
> python 01-google-adk/agent.py      # warm each folder: packages cached + traces created
> python 03-langgraph/agent.py
> python 04-deepagents/agent.py
> python 05-agno/agent.py
> python 06-langsmith/trace_demo.py
> ```
> Have the LangSmith UI logged in on the big screen (project `agents-workshop`). Keep
> [`references/`](references/) open — verified, offline API notes if Wi-Fi is flaky.
>
> **Everything below was executed end-to-end on 2026-06-07 and verified to run.** Models are
> `gpt-4o-mini` (OpenAI) and `gemini-flash-latest` (Google) — small/cheap by design.

---

## Verified corrections baked in (read me first)

Research sub-agents checked every API against live docs / PyPI / GitHub on 2026-06-07.
These differ from the original spec — they are already fixed in the notebook & repo:

1. **`fleet-deepagents-export` is `0.0.1` on PyPI.** A `>=0.1` pin installs nothing — the
   install cell and `requirements.txt` use `>=0.0.1`. (If the install cell errors on this
   line, that's the cause.)
2. **`create_react_agent` is deprecated** (LangGraph 1.x) → successor `from langchain.agents
   import create_agent` with **`system_prompt=`** (was `prompt=`). The old import still works;
   the notebook shows both.
3. **Use `InMemorySaver`**, not `MemorySaver` (the v0 name) — Segment 3 Step C.
4. **The Deep Agents email sample tool is `send_email`** (not `draft_email`), gated by
   `interrupt_on={"send_email": True}` for human-in-the-loop. The notebook uses a safe **mock**
   `send_email`; the real HITL pattern is shown in the cell right after 4.2.
5. **A Fleet export contains `AGENTS.md` + `config.json` + `tools.json`** (no `deepagents.toml`).
   `deepagents.toml` belongs to a *deployable deep agent* (`[agent]` name + model) — a different thing.
6. **LangSmith evaluators take `(inputs, outputs, reference_outputs)`** and
   `create_examples(examples=[{"inputs":…,"outputs":…}])` (current SDK ≥ 0.2).
7. **ADK 2.x is a breaking release.** `LlmAgent`/`SequentialAgent`/`Runner`/`run_async` are the
   verified path; `InMemoryRunner` and `Parallel/LoopAgent` import paths were NOT confirmed — don't
   improvise them live.

---

## Segment 1 — Architecture Taxonomy (25 min)

- **Opening line:** "Before we touch a framework, let's agree on the five shapes every
  agent system is built from — because each tool we use today just pre-builds one of them."
- **Demo vs. explain:** All explain. Walk the five ASCII diagrams; spend the most time on
  ReAct (it's the substrate for everything else) and the multi-agent shared-state diagram
  (it's where production goes).
- **Land the cheat-sheet table** at the end — refer back to its "Framework default" column
  as each later segment opens. Note: "ReAct / plan-and-execute / reflection" are industry
  names; LangGraph's own docs say prompt-chaining / routing / orchestrator-worker /
  evaluator-optimizer / agents. Use the industry names to reason across frameworks.

## Segment 2 — Google Agents CLI & ADK (25 min)

- **Opening line:** "Agents CLI is not a coding agent — it's a skills pack that makes your
  coding agent good at ADK. Underneath it all is plain-Python ADK, which we'll run live."
- **Demo vs. explain:**
  - *Layer A (CLI):* **explain** — read the prompts and the commands they trigger. Do NOT
    try to live-deploy to Cloud Run (needs GCP project + billing). The caveman quickstart is real.
  - *Layer B (ADK Python):* **demo live** — run 2B.1, 2B.2 (single LlmAgent + tool), then
    2B.3 (SequentialAgent researcher→summarizer). A standalone copy is `examples/adk_news_agent/`.
- **Why ADK over the others:** "Google-native, best for Cloud Run + Vertex AI deployments."

## Segment 3 — LangGraph (30 min)

- **Opening line:** "Now we drop to maximum control: the agent loop *is* a graph you own."
- **Demo vs. explain:** Demo all three steps live. Step A (raw StateGraph) is the payoff —
  show `graph.stream()` so they watch nodes fire. Step B: "same loop, three lines" — and
  flag that `create_react_agent` is now deprecated in favour of `create_agent`. Step C:
  same `thread_id` → it remembers.
- **Why LangGraph over the others:** "Maximum control over the agent loop, best for
  production reliability and custom orchestration."

## Segment 4 — Deep Agents (25 min)

- **Opening line:** "Deep Agents is the batteries-included end: built-in planning,
  filesystem, and subagents — you bring tools and a prompt."
- **Demo vs. explain:** Demo 4.1/4.2 (watch it call `write_todos` before executing) and
  4.3 (cross-session memory recall). Explain the HITL `interrupt_on` cell, the project-structure,
  Fleet-export, and comparison markdown cells — don't run those. The convention layout and the
  Fleet template both have real copies under `examples/`.
- **Why Deep Agents over the others:** "Batteries-included for long-running coding/task
  agents, with built-in multi-tenancy and LangSmith deployment."

## Segment 5 — Agno (10 min)

- **Opening line:** "Agno reframes agents as an operating system — runtime, sessions, RBAC,
  lifecycle — not just an SDK." (Its runtime is **AgentOS**.)
- **Demo vs. explain:** Concepts explained from the markdown; then a **live visual-builder
  demo at app.agno.com** — build one agent with one tool, export, *read* the generated code.
  No agent-building code runs in the notebook. The three layers Agno persists are
  **Sessions · User Memories · Knowledge** (use those verbatim names).
- **Why Agno over the others:** "Agent OS positioning — think runtime lifecycle, not just SDK."

## Segment 6 — LangSmith (50 min)

- **Opening line:** "Everything we built is invisible until we trace it. This is the
  observability + evaluation layer that turns demos into production."
- **Demo vs. explain:** Demo all of 6A–6C live, switching to the LangSmith UI after each
  block. 6B (datasets + evals) is the centerpiece — run the evaluation and open the
  experiment comparison view. End on 6C feedback + `tracing_context`.
- **Why LangSmith:** "It's framework-agnostic — it traces ADK, LangGraph, and Deep Agents
  the same way, and the eval loop is how you stop guessing."

---

## Timing Checkpoints

- **By 50 min:** Architecture (Seg 1) + ADK CLI demo + ADK Python (Seg 2) done → start break.
- **By 65 min (break over):** Ready to start LangGraph.
- **By 95 min:** LangGraph (Seg 3) + Deep Agents (Seg 4) done.
- **By 105 min:** Agno (Seg 5) done, LangSmith starting.
- **By 155 min:** LangSmith (Seg 6) done, session over.

---

## Failure Recovery

- **Rate limit hit:** switch to a pre-run cell-output screenshot; don't retry live more than once.
- **Package install fails:** have a fallback **Google Colab** notebook link ready (same `.ipynb`,
  add a key-entry cell at the top using `getpass`).
- **`fleet-deepagents-export` install error:** it's the version pin — must be `>=0.0.1` (latest is 0.0.1).
- **LangSmith traces not appearing:** confirm `LANGSMITH_TRACING` is the **string `"true"`**,
  not the boolean `True`; confirm `LANGSMITH_API_KEY` is set; refresh the `agents-workshop` project.
- **ADK `SequentialAgent` fails:** fall back to showing just the single `LlmAgent` (2B.2);
  describe the pipeline verbally. (ADK 2.x is breaking — if imports fail, pin `google-adk>=2,<3`.)
- **ADK `create_session` await mismatch:** the notebook already wraps it in try/except — if it
  still errors, restart kernel and re-run Cell 2 then 2B.
- **Deep Agents memory cell errors:** the store-backed `CompositeBackend` API can shift across
  `deepagents` minor versions — if 4.3 fails, fall back to 4.1/4.2 and explain memory from the markdown.
- **Fleet export demo fails:** walk through `examples/fleet_export_template/agent.py` verbally
  (the `load_agent_components` + `create_deep_agent(model=, middleware=, **components)` call).
- **`create_react_agent` deprecation warning:** harmless. The notebook uses
  `from langgraph.prebuilt import create_react_agent` (still re-exported). The successor is
  `from langchain.agents import create_agent` (`system_prompt=`).

---

## LangSmith URLs to Have Open

Replace `<org>` with your workspace/org slug.

- **Project page:** https://smith.langchain.com/o/<org>/projects
- **Trace view (filter by project `agents-workshop`):** https://smith.langchain.com/o/<org>/runs
- **Evaluation results / datasets:** https://smith.langchain.com/o/<org>/datasets
- **Monitoring:** https://smith.langchain.com/o/<org>/monitor

---

## Key Content From Screenshots to Reference During Class

Have these diagrams/tables on a slide; reference verbally while the matching notebook cell runs.

- **LangGraph deployment architecture (4 layers):** your code → `langgraph` OSS →
  `langgraph-api` → infrastructure (checkpointer, store, records, Redis). Use during Seg 3
  Step C to explain where state actually lives in a deployment.
- **LangGraph storage options table:**
  - *Checkpointer* = **thread-scoped** (short-term memory; resume a conversation).
  - *LangGraph Store* = **deployment-scoped** (long-term, cross-thread memory; namespaces).
  - *Local filesystem* = **container-local** (ephemeral scratch).
- **Deep Agents project structure (verified):** a *deployable* `deep_agent/` has `agent.py`
  + `AGENTS.md` + `deepagents.toml` (`[agent]` name + model) + optional `skills/`. Subagents
  are passed in code via `subagents=[...]`; per-user memory is a `StoreBackend` namespace
  (not a `user/` dir); `mcp.json` loaded if present. (Seg 4 structure cell + `examples/deepagents_email_agent/`.)
- **Auth flow diagram:** Client App → Auth Provider → Agent Server; `@auth.authenticate`
  validates the JWT, `@auth.on` handlers gate resources. Use when discussing Deep Agents
  built-in multi-tenancy (Seg 4 comparison cell).
- **Assistant Context pattern:** a `ContextSchema` dataclass passed via
  `create_deep_agent(..., context_schema=...)` to give each assistant its own persona —
  mention as the "one tool, many personas" extension of the Seg 4 exercise.

---

## Quick Why-This-Over-X Recap (for the Q&A)

| Framework   | One-line positioning |
|-------------|----------------------|
| **ADK**       | Google-native; best for Cloud Run + Vertex AI deployments. |
| **LangGraph** | Maximum control over the agent loop; best for production reliability & custom orchestration. |
| **Deep Agents** | Batteries-included for long-running coding/task agents; built-in multi-tenancy + LangSmith deploy. |
| **Agno**      | Agent OS positioning — runtime lifecycle, sessions, RBAC — not just an SDK. |
| **LangSmith** | The framework-agnostic observability + evaluation layer that ties all of the above together. |
