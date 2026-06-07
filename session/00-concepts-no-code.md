# Concepts — phase by phase (read-aloud, no code)

> Presenter notes. Each **▶ Say** line is meant to be spoken roughly as written. Everything
> here is grounded in the *installed* package source and official docs (cited at the end).

---

## Phase 0 — What an agent actually is (the loop)

▶ **Say:** "Before any framework, let's agree on what an agent *is*, because every tool today
is just a nicer way to build the same loop."

An LLM agent is a **loop**:

1. The model reads the conversation so far.
2. It decides to do one of two things: **answer**, or **call a tool**.
3. If it calls a tool, the runtime runs that tool and appends the result to the conversation.
4. The model is called again with that new information — and it loops until it stops asking for tools.

That's it. That loop has a name — **ReAct** (Reason + Act). Planning, memory, multi-agent,
human-in-the-loop — everything we'll see today is a *refinement* of this one loop.

▶ **Say:** "If you wrote this by hand, four things are genuinely hard. Frameworks exist to do
exactly these four for you."

The four hard parts:
1. **Describing your tools to the model** in the exact JSON schema its API expects.
2. **Parsing** the model's tool-call request (name + arguments) reliably.
3. **Executing** the tool and feeding the result back in the right message format.
4. **Persisting state** so the loop survives across turns, restarts, and approvals.

Hold onto those four. The next two phases are about how frameworks make #1–#2 and #4 disappear.

---

## Phase 1 — Tool-calling, abstracted away

▶ **Say:** "You will not write a single line of JSON schema today. You write a normal function;
the framework turns it into a tool the model can call."

What actually happens under the hood, in every framework here:

- You write a **typed function with a docstring**. (`def get_weather(city: str) -> str: "..."`)
- The framework **introspects** the signature and docstring and **generates a JSON schema** —
  the function name, the parameters, their types, and the description. This is the format
  OpenAI calls *"tools"* and Google calls *"function declarations."*
- On every model call, the framework **attaches those schemas** to the request (LangChain calls
  this `bind_tools`).
- When the model answers with a **tool call** — a name plus JSON arguments — the framework
  **validates** the arguments against the schema, **calls your function**, captures the return
  value, **wraps it as a tool message**, and **loops** back to the model.

So the three things that are tedious and error-prone — schema generation, argument parsing, and
the call-result-loop — are *gone*. You write the function; the function *is* the tool.

The same idea wears three different jackets:
- **LangChain / LangGraph / Deep Agents:** the `@tool` decorator builds the schema; a prebuilt
  "tool node" executes the calls inside the graph.
- **Google ADK:** you hand a **plain Python function** to the agent and ADK **auto-wraps it** as a
  `FunctionTool`, generating a Gemini *function declaration* from the type hints and docstring.
- **Agno:** you pass a plain function in `tools=[...]`; Agno generates the schema and runs the loop.

▶ **Say:** "Three SDKs, one concept. The function is the tool. The schema is generated. The loop
is handled. That's the first thing you never build again."

---

## Phase 2 — Memory, abstracted away

▶ **Say:** "Agents feel magical when they 'remember.' There's no magic — there's a persistence
layer the framework gives you, and you just pick where it writes."

There are **two** kinds of memory, and they're different mechanisms:

**Short-term memory — within one conversation.**
The runtime takes a **checkpoint** of the agent's *entire state* after every step, keyed by a
**`thread_id`**. Re-invoke the agent with the same `thread_id` and it **resumes exactly where it
left off**. This one mechanism gives you three things at once:
- the agent "remembers" earlier turns in the same conversation,
- **human-in-the-loop** can pause mid-run and resume later (the paused state is just a checkpoint),
- and the agent **survives a crash or restart**.

And because it's an interface, you swap the storage — in-memory for a demo, SQLite locally,
Postgres in production — **without touching your agent code**.

**Long-term memory — across conversations and users.**
A separate, **namespaced store** (key–value, often vector-searchable) holds durable facts the
agent reads and writes — "Sarah prefers email," a user's projects, prior decisions. It's scoped
per user or per agent, so different users don't see each other's memory.

Every framework here ships both, under different names:
- **LangGraph:** a **checkpointer** (short-term, thread-scoped) and a **store** (long-term, cross-thread).
- **Deep Agents:** the same, plus **file-style memory** — it loads `AGENTS.md` files into the
  prompt and can route a `/memories/` path to a persistent store.
- **Google ADK:** a **SessionService** (in-memory, database, or Vertex-managed) that holds the
  session's events and state.
- **Agno:** a **db** for session history, a **memory manager** for learned user facts, and
  **knowledge** for retrieval over documents — three layers, one object.

▶ **Say:** "You never write the persistence layer. You choose a backend and pass a thread or
user id. Short-term is a checkpointer; long-term is a store. That's the second thing you never
build again."

---

## Phase 3 — So what are you actually *not* building?

▶ **Say:** "Let's make the value concrete. Here's the plumbing these frameworks hand you. You
write tools and a prompt — this list is the other 90%."

1. Tool schema generation + the call/result loop (Phase 1)
2. Conversation state, checkpointing, resume-after-crash (Phase 2)
3. Long-term, per-user memory and retrieval (Phase 2)
4. **Structured output** — forcing the model to return validated JSON
5. **Streaming** — token-by-token and step-by-step, for responsive UIs
6. **Retries and error handling** around flaky model and tool calls
7. **Human-in-the-loop** — pause for approval, then resume
8. **Multi-agent / subagents** — delegate to specialists with isolated context
9. **Planning and context management** — to-do lists, auto-summarization of long histories
10. **Tracing and evaluation hooks** — every step observable (that's LangSmith, Phase 6)
11. A **deployment runtime** — a real server with threads, auth, and scaling (Phase 7)

▶ **Say:** "Building two or three of these well is a quarter of engineering. The frameworks
ship all of them. The question stops being 'how do I build an agent' and becomes 'which harness
fits my constraints.'"

---

## Phase 4 — Deep Agents: the production-grade harness, in depth

▶ **Say:** "This is the one that 'takes care of everything.' Where LangGraph hands you the parts
to assemble the loop, Deep Agents hands you the loop already assembled as a *production harness* —
and you bring tools and a prompt."

Here's what one `create_deep_agent(...)` call actually assembles — verified from the installed
source. It builds a **stack of middleware** on top of a LangGraph agent, in this order:

1. **Planning** — a `write_todos` tool so the agent drafts and tracks a plan before executing.
2. **Skills** — loads on-demand instruction files ("skills") only when relevant.
3. **Filesystem** — a full virtual file system: `ls`, `read_file`, `write_file`, `edit_file`,
   `glob`, `grep` — *and* it enforces **permissions** on those tools (a security layer).
4. **Subagents** — a `task` tool that spins up **specialist subagents with their own isolated
   context window**, each with its *own* full stack (planning, files, summarization).
5. **Summarization** — when the conversation grows large, it **auto-compresses** older context so
   the agent doesn't blow past the context window. You never hand-manage tokens.
6. **Tool-call repair** — middleware that **fixes malformed tool calls** instead of crashing.
7. **Async / remote subagents** — background subagents that run as separate deployments.
8. **Model-specific "harness profiles"** — tuned prompts and middleware per model family
   (Claude Sonnet / Opus / Haiku, OpenAI Codex). The harness adapts to the model you pick.
9. **Prompt caching** — automatic Anthropic prompt caching for cost and latency (a no-op on
   other providers, so it's always safe to leave on).
10. **Long-term memory** — loads your `AGENTS.md` memory files into context.
11. **Human-in-the-loop** — `interrupt_on={"send_email": True}` pauses the run for a human to
    approve, edit, or reject *before* a sensitive tool runs.

Then there's the production engineering you'd never even think to build, but which decides
whether an agent survives real traffic:

- **It scales the state correctly.** Long agent runs accumulate huge message histories. Deep
  Agents stores messages through a *delta* channel that turns checkpoint growth from **O(N²) into
  O(N)** — the difference between an agent that runs for hours and one that grinds to a halt.
- **Security guarantees are non-negotiable.** The filesystem and subagent middleware are marked
  **non-removable** — you cannot accidentally strip the layer that enforces file permissions.
- **Permissions are first-class:** every tool call can be **allowed, denied, or escalated to a
  human** by rule, evaluated in order.
- **Code execution is sandboxed.** The `execute` shell tool only runs if you give it a **sandbox
  backend** — local, a remote sandbox, or your own — so an agent never runs shell commands on
  your laptop by accident.
- **Backends are pluggable.** Where files and state live — in graph state, on disk, in a
  LangGraph store, in LangChain's Context Hub, or in a sandbox — is a swap-in choice, not a rewrite.
- **It's observable by birth.** Every run is auto-tagged so it **identifies itself in LangSmith**.

And the foundation underneath all of it: a Deep Agent **is a LangGraph graph**. So it inherits
durability, streaming, checkpointing, and — crucially — a **one-command path to a managed
deployment** (Phase 7).

▶ **Say:** "So the honest pitch is: LangGraph when you want to *own* the loop; Deep Agents when
you want the loop to already *be* a production harness — planning, a file system, subagents,
auto-summarization, human approval, sandboxed execution, prompt caching, per-model tuning — and
you'd rather spend your time on tools and prompts than on rebuilding all of that."

---

## Phase 5 — Agno and Google: the fastest to stand up

▶ **Say:** "If Deep Agents is the most *complete*, these two are the most *immediate* — shortest
path from nothing to a running agent."

**Agno — easiest to set up.**
A single `Agent(...)` call takes a model, your tools, a `db`, and a couple of flags — and you get
a tool-calling agent **with session storage and cross-session user memory already wired in**. The
batteries arrive as keyword arguments, not as plumbing you assemble. It's **model-agnostic** — one
line swaps OpenAI for Gemini. And when you're ready to serve it, **AgentOS** turns the same agent
into a running API (sessions, memory, audit logs) without a rewrite. Lowest ceremony of anything
we'll show: persistence and memory in the constructor.

**Google ADK + Agents CLI — easiest on Google, fastest to a real project.**
Two moves make Google the quickest to a *production-shaped* project:
- `agents-cli create` **scaffolds an entire project in one command** — the agent, a test suite,
  an evaluation harness, a Dockerfile, deployment config — not just a snippet.
- `adk web` gives you an **instant local chat-and-trace UI** to talk to the agent and watch its
  steps, with zero UI code.
- And `adk deploy` ships it to a **fully managed runtime in a single line** (Phase 7).

▶ **Say:** "Rule of thumb: want an agent running in five minutes *with* memory — reach for Agno.
On Google Cloud and want a managed, scaffolded, deployable project — reach for ADK. Want maximum
control of the loop — LangGraph. Want a batteries-included production harness — Deep Agents.
And whichever you pick, you observe and evaluate it in LangSmith."

---

## Phase 6 → Observe and deploy

Everything we build is invisible until it's traced, and it's a prototype until it's deployed.
That's the last act — see [`07-deployment-no-code.md`](07-deployment-no-code.md): how each of
these deploys, and how all five report into a single pane of glass in **LangSmith**.

---

### Sources (verified June 2026)
- Deep Agents internals — read directly from the installed `deepagents 0.6.8` source (`graph.py`,
  `middleware/`, `backends/`).
- Deep Agents overview & comparison: https://docs.langchain.com/oss/python/deepagents/overview
- LangGraph memory & persistence: https://docs.langchain.com/oss/python/langgraph/add-memory
- Google ADK tools (function tools auto-wrap): https://adk.dev/tools-custom/function-tools/
- Agno (Agent OS, memory layers): https://docs.agno.com/introduction
- Verified API notes for every framework: see the repo's [`references/`](../references/) folder.
