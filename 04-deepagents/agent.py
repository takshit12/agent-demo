"""Deep Agents — deep-research assistant (Workshop Segment 4, the climax).

Every framework demo in this workshop shares ONE use case — a research assistant
powered by live web search (Tavily). Deep Agents is where it goes *deep*: this
file puts the framework's signature capabilities on display, all at once.

WHAT THIS DEMO SHOWS
  1. PLANNING          — the agent writes a todo list with `write_todos`.
  2. SUBAGENTS         — it delegates per-subtopic research to a `researcher`
                         subagent (its own context window) via the `task` tool.
  3. VIRTUAL FILESYSTEM— it writes a structured `report.md` with `write_file`,
                         which lands as a REAL file on disk (FilesystemBackend).
  4. LONG-TERM MEMORY  — durable notes under `/memories/` persist in a LangGraph
                         Store, so a LATER session (a different thread) RECALLS
                         the user's stated preferences and past research topics.
  5. MIDDLEWARE        — the auto-composed deepagents middleware stack (planning,
                         filesystem, subagents, summarization, prompt-caching),
                         plus the always-on `MemoryMiddleware` that injects the
                         persisted preferences file into every prompt.
  6. SKILLS            — a progressively-disclosed `concise-summary` skill.
  7. CONTEXT HUB       — OPTIONAL, env-gated: persist the agent's files to a
                         commit-hash-VERSIONED LangSmith Hub agent repo.

The single custom tool is `web_search` (Tavily). The main agent orchestrates;
the researcher subagent does the per-subtopic digging and returns cited findings.

Run:
    python agent.py
Deploy (reads deepagents.toml + AGENTS.md):
    uv tool install deepagents-cli && deepagents deploy

────────────────────────────────────────────────────────────────────────────
HOW DEEPAGENTS COMPOSES MIDDLEWARE  (verified against deepagents 0.6.8 source —
graph.py:create_deep_agent). `create_deep_agent` auto-builds this stack so you
don't have to. Order, top → bottom:

    TodoListMiddleware            ← the `write_todos` planning tool        (1)
    SkillsMiddleware              ← present because we pass `skills=`       (6)
    FilesystemMiddleware          ← ls/read/write/edit/glob/grep + backend  (3)
    SubAgentMiddleware            ← the `task` tool (present: `subagents=`)  (2)
    SummarizationMiddleware       ← auto-summarizes history near the limit
    PatchToolCallsMiddleware      ← repairs malformed tool calls
    ── your `middleware=[...]` is inserted here ──
    AnthropicPromptCachingMiddleware  (no-ops for non-Anthropic models)
    MemoryMiddleware              ← present because we pass `memory=`        (4,5)
    HumanInTheLoopMiddleware      ← only if `interrupt_on=`/permissions set

We lean on the auto-stack rather than hand-listing middleware — that's the
batteries-included point of deepagents. `memory=` and `skills=` are the two
toggles that light up rows 4–6 above.
────────────────────────────────────────────────────────────────────────────
"""

from __future__ import annotations

import os
from pathlib import Path

from deepagents import create_deep_agent
from deepagents.backends import CompositeBackend, FilesystemBackend, StoreBackend
from dotenv import load_dotenv
from langgraph.store.memory import InMemoryStore
from tavily import TavilyClient

load_dotenv()  # read TAVILY_API_KEY + OPENAI_API_KEY (+ LANGSMITH_*) from repo-root .env

MODEL = "openai:gpt-4o-mini"
HERE = Path(__file__).parent
SYSTEM_PROMPT = (HERE / "AGENTS.md").read_text(encoding="utf-8")

_tavily = TavilyClient()  # reads TAVILY_API_KEY from the environment


def web_search(query: str) -> str:
    """Search the web for current information about a query and return the top results."""
    try:
        resp = _tavily.search(query, max_results=3, include_answer=True)
        lines = []
        if resp.get("answer"):
            lines.append(resp["answer"])
        for r in resp.get("results", []):
            lines.append(f"- {r['title']}: {r['content'][:200].strip()} ({r['url']})")
        return "\n".join(lines) if lines else "No results found."
    except Exception as e:
        return f"(web search unavailable: {type(e).__name__})"


# ── SUBAGENT ───────────────────────────────────────────────────────────────
# A focused research SUBAGENT. The main agent hands it ONE subtopic at a time via
# the built-in `task` tool; it does the web_search work in its own context window
# and returns tight, source-cited findings. Schema confirmed against the installed
# deepagents 0.6.8 source (deepagents.middleware.subagents.SubAgent): a dict with
# required name/description/system_prompt and an optional tools list.
researcher = {
    "name": "researcher",
    "description": (
        "Researches a single subtopic using web_search and returns concise, "
        "source-cited findings. Delegate one focused subtopic per call."
    ),
    "system_prompt": (
        "You are a focused research assistant. You are given ONE subtopic.\n"
        "1. Call `web_search` one or more times to gather current information.\n"
        "2. Return 3-6 tight bullet points of findings, each ending with its "
        "source URL in parentheses.\n"
        "Be factual and concise. Do not write a report — just return the findings."
    ),
    "tools": [web_search],
}


# ── LONG-TERM MEMORY (the headline add) ─────────────────────────────────────
# A LangGraph `BaseStore` is the durable, CROSS-THREAD home for the agent's
# long-term memory. Unlike graph state (which is per-thread/per-conversation),
# a Store persists across threads — so a *later* session recalls what an earlier
# one learned about the user.
#
# We use `InMemoryStore`, which keeps the data in this Python process. That is
# enough to DEMONSTRATE cross-thread recall (run the agent twice with two
# different `thread_id`s sharing this one `store` object — see __main__). For
# TRUE cross-process durability (data that survives a restart), swap in a
# database-backed BaseStore with the SAME interface, e.g.:
#
#     from langgraph.store.postgres import PostgresStore   # pip install langgraph-checkpoint-postgres
#     store = PostgresStore.from_conn_string(os.environ["DATABASE_URL"]); store.setup()
#
# ...and (for full conversation continuity) pair it with a checkpointer, e.g.
# `from langgraph.checkpoint.postgres import PostgresSaver`. Nothing else in this
# file changes — that's the BaseStore abstraction doing its job.
memory_store = InMemoryStore()

# Where durable memory lives in the Store's key-space. The namespace factory
# receives the LangGraph Runtime; returning a constant tuple keeps ALL threads
# pointed at the SAME memory (that's what makes recall cross-session). Scope it
# per-user in production, e.g. `lambda rt: (rt.context.user_id, "memories")`.
MEMORY_NAMESPACE = ("research_assistant", "memories")

# ── FILESYSTEM + MEMORY BACKEND (CompositeBackend) ──────────────────────────
# A single CompositeBackend routes file paths to two different stores by prefix
# (API confirmed in deepagents.backends.composite.CompositeBackend):
#
#   • "/memories/..."  → StoreBackend  → persists to `memory_store` (cross-thread,
#                        survives the conversation; the long-term-memory channel).
#   • everything else  → FilesystemBackend rooted at THIS folder, virtual_mode=True
#                        → so write_file("report.md") lands a REAL report.md on disk,
#                        while traversal ("..", "~", absolute escapes) is blocked.
#
# We pass `store=memory_store` to StoreBackend explicitly so the SAME store object
# is used on every run regardless of graph wiring (it otherwise resolves via
# get_store() at call time). report.md stays tangible; memories stay durable.
report_backend = FilesystemBackend(root_dir=HERE, virtual_mode=True)
memory_backend = StoreBackend(store=memory_store, namespace=lambda rt: MEMORY_NAMESPACE)
backend: object = CompositeBackend(
    default=report_backend,
    routes={"/memories/": memory_backend},
)

# ── SKILLS ──────────────────────────────────────────────────────────────────
# A "skill" is a directory with a SKILL.md (YAML frontmatter + instructions) that
# deepagents loads via PROGRESSIVE DISCLOSURE: only the name+description sit in the
# prompt; the agent pulls the full instructions on demand. `skills=` points at a
# directory of skills relative to the backend root (here: 04-deepagents/skills).
# We ship `concise-summary` — the house style for the final research recap.
SKILLS_SOURCES = ["skills/"]

# ── CONTEXT HUB + VERSIONING (optional, env-gated) ──────────────────────────
# Set USE_CONTEXT_HUB=1 to persist the agent's files to a LangSmith **Hub agent
# repo** instead of local disk. Every write is a COMMIT, so the repo is
# commit-hash VERSIONED — you get the full history of report.md and can diff/roll
# back revisions in LangSmith. `"-/deepagents-research"` means "my default
# workspace / repo named deepagents-research". Requires LANGSMITH_API_KEY (already
# in .env). The DEFAULT path (above) stays on local disk so the live demo never
# depends on the network — Context Hub is opt-in on purpose.
#
# VERIFIED LIVE on this account (free tier): a push DOES create a persistent,
# commit-hash-versioned repo — confirmed by pulling it back fresh (content +
# 64-char commit hash). One caveat in deepagents 0.6.8: ContextHubBackend parses
# the commit hash from the push URL with a regex expecting a ":<hash>" suffix,
# but LangSmith now returns ".../<repo>/<hash>?query", so the backend doesn't
# echo the hash locally even though the commit lands server-side. Cosmetic only;
# storage + versioning work. (Another reason to keep this branch off by default.)
if os.getenv("USE_CONTEXT_HUB"):
    from deepagents.backends import ContextHubBackend

    # Files (incl. report.md) now persist and version in the Hub repo. For brevity
    # this routes everything to the Hub; wrap it in a CompositeBackend if you want
    # to keep "/memories/" on the Store instead.
    backend = ContextHubBackend("-/deepagents-research")


# ── ASSEMBLE THE DEEP AGENT ─────────────────────────────────────────────────
# The long-term-memory home is the BACKEND, not the graph:
#   • StoreBackend(store=memory_store) (above) holds the durable, cross-thread Store.
#     We deliberately DON'T pass `store=` to create_deep_agent — `langgraph dev`
#     (and LangSmith) inject their own platform persistence and REJECT a graph that
#     bakes in a custom store. The StoreBackend keeps its own `memory_store`, so
#     cross-thread recall works in BOTH `python agent.py` and Studio regardless.
#   • memory=[".../preferences.md"] → MemoryMiddleware loads this file from the
#     backend every run and injects it into the system prompt (the always-on
#     "what I know about this user" channel). On the FIRST run the file doesn't
#     exist yet (the middleware silently skips it); once the agent saves it, every
#     LATER run — on any thread — sees those preferences up front. This is the
#     concrete payoff of memory + middleware composing.
MEMORY_FILE = "/memories/preferences.md"

agent = create_deep_agent(
    model=MODEL,
    system_prompt=SYSTEM_PROMPT,
    tools=[web_search],
    subagents=[researcher],          # → SubAgentMiddleware (the `task` tool)
    skills=SKILLS_SOURCES,           # → SkillsMiddleware (progressive disclosure)
    memory=[MEMORY_FILE],            # → MemoryMiddleware (always-on memory channel)
    backend=backend,                 # → FilesystemMiddleware (report.md on disk + /memories/)
    # NOTE: deliberately NO `store=` here — `langgraph dev`/LangSmith inject their own
    # persistence and reject a graph with a baked-in store (see comment above). The
    # StoreBackend already holds `memory_store`, so cross-thread memory still works.
    # interrupt_on={"write_file": True},  # OPTIONAL human-in-the-loop: pause for
    # approval before a tool runs. A read-only research agent doesn't need it; it
    # shines when an agent takes a consequential action (send/commit/delete).
)


_SEED_MEMORY = (
    "# What I know about this user\n"
    "- Name: Alice.\n"
    "- Audience: a hands-on engineering workshop.\n"
    "- Preference: keep the final summary to <=5 tight bullet points.\n"
    "- Past research topics: AI agent frameworks (LangGraph, ADK, Agno).\n"
)


def _persist_seed_memory() -> None:
    """Demo helper: pretend a PRIOR session already learned the user's prefs.

    Writes the durable memory file THROUGH the backend so it lands under the exact
    Store key the agent's tools (and `MemoryMiddleware`) read from — the
    CompositeBackend strips the "/memories/" route prefix before handing the key
    to the StoreBackend, so seeding via the backend (not a raw `store.put`)
    guarantees the keys match. This makes the very first run below visibly RECALL
    the preference (otherwise we'd burn a throwaway turn just to teach the agent
    something to remember). In real use the agent writes this itself via
    `write_file`/`edit_file` when the user states a preference — see AGENTS.md.
    Idempotent: `backend.write` no-ops (returns an error) if the file exists.
    """
    backend.write(MEMORY_FILE, _SEED_MEMORY)


if __name__ == "__main__":
    # Sanity: the deployed graph ("deep_agent" -> agent.py:agent) must import.
    assert agent is not None, "agent failed to construct"

    # Seed a durable memory as if a previous session had saved it.
    _persist_seed_memory()

    topic = (
        "Research the current state of AI agent frameworks — compare LangGraph, "
        "Google ADK, and Agno — and save a structured report to report.md. "
        "Follow any saved preferences you have about how I like summaries."
    )

    # RUN 1 — a fresh "session". thread_id scopes the conversation; the Store
    # (memory) is SEPARATE from the thread, so memory written here outlives it.
    cfg_run1 = {"configurable": {"thread_id": "session-1"}}
    result = agent.invoke(
        {"messages": [{"role": "user", "content": topic}]},
        config=cfg_run1,
    )

    print("\n=== FINAL SUMMARY (run 1, thread=session-1) ===\n")
    print(result["messages"][-1].content)

    # Surface the report — a REAL file on disk thanks to FilesystemBackend.
    report_path = HERE / "report.md"
    print(f"\n=== REPORT ({report_path}) ===\n")
    if report_path.exists():
        text = report_path.read_text(encoding="utf-8")
        print(text if len(text) <= 2000 else text[:2000] + "\n... [truncated]")
    else:
        # Fallback for state-based backends (file lives in returned state).
        print(result.get("files", {}).get("report.md", "(report.md was not produced)"))

    # ── MEMORY RECALL ACROSS SESSIONS ───────────────────────────────────────
    # RUN 2 — a brand-new thread_id ("session-2"). It shares NOTHING with run 1
    # except the `store`. We ask a question that can only be answered from the
    # persisted memory, proving cross-session recall via the Store.
    print("\n=== MEMORY RECALL (run 2, thread=session-2, fresh conversation) ===\n")
    cfg_run2 = {"configurable": {"thread_id": "session-2"}}
    recall = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": (
                        "Without searching the web, what do you already know about "
                        "me and my summary preferences? List my past research topics too."
                    ),
                }
            ]
        },
        config=cfg_run2,
    )
    print(recall["messages"][-1].content)

    # Show the raw durable memory the Store is holding (the cross-thread vehicle).
    # Read it back through the backend so the lookup uses the same routed/stripped
    # key the agent's tools use; also list the underlying Store key for proof.
    dl = backend.download_files([MEMORY_FILE])[0]
    keys = [it.key for it in memory_store.search(MEMORY_NAMESPACE)]
    print(f"\n--- durable memory via backend {MEMORY_FILE}  (Store namespace={MEMORY_NAMESPACE}, keys={keys}) ---")
    print(dl.content.decode("utf-8") if dl.content else "(no memory persisted)")
