# FAQ — taking these frameworks from demo to production

*Companion to [`SESSION.md`](./SESSION.md). The session builds the **same research assistant**
(a Gemini/OpenAI model + one live `web_search` tool backed by Tavily) five times across Google ADK,
Google Agents CLI, LangGraph, Deep Agents, and Agno, then traces/evaluates/deploys them with
LangSmith. This document answers the questions attendees actually ask afterward: "how do I put this
in **my** app, deploy it, containerize it, switch the model, change the architecture — and what am I
locked into?"*

Every answer is grounded in the code in this repo. Where a file is named, it's real and you can open it.

---

## 0. The 30-second cheat sheet

| | Google ADK | Agents CLI | LangGraph | Deep Agents | Agno | LangSmith |
|---|---|---|---|---|---|---|
| **What it is** | Code-first agent SDK | Scaffolding/lifecycle CLI for ADK | You-own-the-loop graph engine | Batteries-included harness on LangGraph | "Agent OS" SDK + runtime | Observability + eval + deploy plane |
| **Runtime unit** | `LlmAgent` + `Runner` | (generates an ADK `App`) | compiled `StateGraph` / `create_agent` | `create_deep_agent(...)` (a LangGraph graph) | `Agent` / `AgentOS` (FastAPI) | n/a (sidecar) |
| **Embed in my app?** | Yes (import `Runner`) | n/a | Yes (`.invoke`/`.stream`) | Yes (`.invoke`/`.stream`) | Yes (`.run`/`.arun`) | Yes (env vars + `@traceable`) |
| **Run as a service** | `adk api_server` | scaffolds Dockerfile | `langgraph dev`/Platform | `langgraph`/`deepagents` deploy | `AgentOS.get_app()` (uvicorn) | SaaS / self-host |
| **Model switch** | string / `LiteLlm(...)` | same as ADK | swap chat-model class | `"provider:model"` string | swap `models.*` import |
| **Native deploy target** | Cloud Run / Vertex Agent Engine | Cloud Run / Agent Engine | LangGraph Platform / self-host | LangGraph Platform / self-host | **your** cloud + **your** DB | LangSmith cloud / self-host |
| **Deploy anywhere?** | ✅ (it's Python) | ✅ | ✅ (OSS server) | ✅ (OSS server) | ✅✅ (runs entirely in your infra) | ✅ (self-host tier) |
| **Primary lock-in** | Gemini/Vertex idioms | ADK conventions | graph API (deploy is open) | the middleware stack | Agno API (infra is yours) | the SaaS itself |

**One-line rule of thumb:** the *agent logic* (your tool function, your system prompt, your model
choice) is portable everywhere — it's the **orchestration runtime and the persistence/observability
plumbing** that differ. That's exactly where lock-in lives, and exactly what you have to move when
you switch frameworks.

---

## 1. "How do I use this in my own app?"

There are only two integration shapes, and every framework supports both:

- **Library / embedded** — `import` the agent object and call it inline (in a FastAPI route, a Celery
  worker, a script, a notebook). You own the process.
- **Service** — the framework hands you an HTTP server (usually FastAPI) so other apps call your
  agent over the network.

### Google ADK
The agent is a plain object (`root_agent` in `01-google-adk/research_agent/agent.py`). You drive it with a `Runner`
that streams events; you keep the one where `event.is_final_response()` is true:

```python
runner = Runner(agent=root_agent, app_name="myapp", session_service=InMemorySessionService())
content = types.Content(role="user", parts=[types.Part(text=query)])
async for event in runner.run_async(user_id=uid, session_id=sid, new_message=content):
    if event.is_final_response():
        answer = event.content.parts[0].text
```

- **Embed:** put exactly that in your request handler.
- **Service:** `adk api_server 01-google-adk` gives you a FastAPI server with session endpoints for
  free; `adk web` gives a chat+trace UI. The unit you deploy is the exported `root_agent` (or, in the
  scaffolded `02-google-agents-cli` project, the `App(root_agent=...)` object).

### LangGraph
`graph` / `create_agent(...)` in `03-langgraph/agent.py` is a standard runnable:

```python
result = graph.invoke({"messages": [{"role": "user", "content": q}]}, config={"configurable": {"thread_id": tid}})
# or graph.stream(...) / await graph.ainvoke(...)
```

- **Embed:** call `.invoke`/`.stream` directly — it's just an object.
- **Service:** export `graph` at module level (the file does this on purpose) and point
  `langgraph.json` at it (`"langgraph_agent": "./agent.py:graph"`). `langgraph dev` then serves it as
  a local Agent Server with a REST/SSE API + Studio UI.

### Deep Agents
Identical to LangGraph — `create_deep_agent(...)` **returns a LangGraph graph**, so the same
`.invoke`/`.stream` interface and the same `langgraph.json` mechanism apply (`"deep_agent":
"./agent.py:agent"` in `04-deepagents/langgraph.json`). Anything you can do with a LangGraph graph in
your app, you can do with a deep agent.

### Agno
`agent` in `05-agno/agent.py` is callable directly:

```python
agent.run("...", user_id="alice", session_id="s1")        # returns a result object
agent.print_response("...", user_id="alice", session_id="s1")  # prints (demo convenience)
```

- **Embed:** call `.run()` / `await agent.arun()` in your code.
- **Service:** `AgentOS(agents=[agent]).get_app()` (see `05-agno/agent_os.py`) returns a **FastAPI
  app** — serve it with uvicorn and you've got streaming endpoints, session/run history, and an
  audit-logged control plane, all in **your** process.

### LangSmith
Not an agent runtime — it's the glass box around the others. You "use it in your app" by setting two
env vars and (optionally) decorating functions:

```python
os.environ["LANGSMITH_TRACING"] = "true"     # the STRING "true" — classic gotcha
os.environ["LANGSMITH_PROJECT"] = "agents-workshop"
# LangChain-family agents trace automatically; @traceable wraps any function; wrap_openai wraps a raw client
```

---

## 2. "How do I switch the model?"

This is the **most portable** change in every framework — usually one line — because the model is
deliberately decoupled from the loop.

| Framework | Today (in the demo) | Switch to another model |
|---|---|---|
| **ADK** | `model="gemini-flash-latest"` | another Gemini string, or **any provider via LiteLLM**: `model=LiteLlm("openai/gpt-4o")` / `LiteLlm("anthropic/claude-...")` |
| **Agents CLI** | `Gemini(model="gemini-flash-latest", ...)` | same as ADK (it generates ADK code) |
| **LangGraph** | `ChatOpenAI(model=OPENAI_MODEL, temperature=0)` | swap the class: `ChatAnthropic(...)`, `ChatGoogleGenerativeAI(...)`, or provider-agnostic `init_chat_model("anthropic:claude-...")` |
| **Deep Agents** | `model="openai:gpt-4o-mini"` | change the `"provider:model"` string (`"anthropic:claude-..."`, `"google:gemini-..."`), or pass a LangChain chat-model object for fine control |
| **Agno** | `OpenAIChat(id="gpt-4o-mini")` | swap the import: `from agno.models.google import Gemini` → `model=Gemini(id=...)` (also Anthropic, etc.) |

**The catch:** ADK is *Gemini-native*. Gemini works first-class (function calling, `types.Content`,
Vertex features); other providers route through the **LiteLLM** shim, which works but is a second-class
path. LangGraph, Deep Agents, and Agno are genuinely provider-agnostic — no provider is privileged.

> Tooling note: tool-calling quality varies by model. The *same* `web_search` function works
> everywhere, but a weaker model may call it less reliably. When you switch models, re-run the
> LangSmith eval in `06-langsmith/evaluate_demo.py` against your dataset before trusting it.

---

## 3. "Can it be deployed anywhere?"

Yes — **all of these are just Python processes**, so anything that runs Python or a container can run
them. What differs is (a) the *managed* deploy target each vendor pushes you toward, and (b) how much
of the runtime is yours vs. theirs.

### Google ADK
- **Native:** `adk deploy cloud_run ...` (containerized service on GCP) or `adk deploy agent_engine
  ...` (Vertex AI Agent Engine, the managed runtime). Polished, one-command, GCP-flavored.
- **Anywhere else:** `adk api_server` is a FastAPI app — containerize it and run on ECS, Fly, Render,
  Kubernetes, a VM, wherever. Nothing forces GCP except the *convenience* paths and Gemini auth.

### Google Agents CLI
Not a runtime — it **scaffolds** a deployable ADK project (Dockerfile, tests, evals, deploy config).
`agents-cli scaffold enhance --deployment-target cloud_run && agents-cli deploy`. The artifact is an
ADK app, so its deploy options are ADK's.

### LangGraph & Deep Agents (same answer — a deep agent *is* a LangGraph graph)
Three tiers, you choose:
1. **Embedded** — import the graph into any Python service. No LangChain infra at all.
2. **Self-hosted Agent Server** — the open-source `langgraph-cli` server (the very thing `langgraph
   dev` runs locally) packaged as a container. Runs on your infra; gives you durable, thread-scoped
   persistence and streaming.
3. **Managed** — `langgraph deploy --name ...` (LangGraph Platform, on LangSmith) or `deepagents
   deploy` (reads `04-deepagents/deepagents.toml`). One command, hosted.

The demo also shows the **ADK-on-LangSmith** trick (`deploy/adk-on-langsmith/`): wrap an ADK `Runner`
as a LangGraph graph with `saf_sdk.adk.wrap(...)`, and now `langgraph deploy` works on an *ADK* agent
too. Point being: "deployable" is rarely a hard wall — you can bridge runtimes.

### Agno
The most "deploy anywhere" of the set by design: `AgentOS` is a **FastAPI app running in your cloud on
your database**. Containerize `agent_os:app`, run it on Cloud Run / ECS / Fly / k8s. The browser
control plane at `os.agno.com` *connects to your server* — **nothing executes on Agno's
infrastructure**, no data leaves your cloud. (See the README: "private by design, nothing leaves your
cloud.")

### LangSmith
SaaS at `smith.langchain.com` by default; an **enterprise self-hosted** option exists. Because ADK and
Agno stream over **OpenTelemetry**, you're not actually trapped — you can point them at Langfuse,
Arize Phoenix, OpenLLMetry, or any OTel backend instead (see §5).

---

## 4. "How do I containerize it?"

They're Python apps, so the base recipe is identical; only the run-command and the
persistence/secret choices differ.

**Base Dockerfile shape (applies to all):**
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
# API keys come in as env/secrets at runtime, NEVER baked into the image:
#   OPENAI_API_KEY / GOOGLE_API_KEY / TAVILY_API_KEY / LANGSMITH_API_KEY
CMD ["<the run command for your framework>"]   # see below
```

| Framework | Generate a Dockerfile for you? | Run command in the container |
|---|---|---|
| **ADK** | `adk deploy cloud_run` builds the image; Agents CLI scaffolds a `Dockerfile` | `adk api_server <dir>` (FastAPI via uvicorn) |
| **LangGraph** | `langgraph build` / `langgraph dockerfile` (reads `langgraph.json`) | the generated Agent Server entrypoint |
| **Deep Agents** | same `langgraph build` (it's a LangGraph graph) | the generated Agent Server entrypoint |
| **Agno** | DIY (it's a plain FastAPI app) | `uvicorn agent_os:app --host 0.0.0.0 --port 7777` |

**Container gotchas the demo deliberately glosses over (fix these for prod):**

1. **Don't ship in-memory persistence.** `InMemorySessionService` (ADK), `InMemorySaver` /
   `InMemoryStore` (LangGraph/Deep Agents), and even a container-local `SqliteDb` (Agno) all die with
   the pod. Point them at a managed DB (see §6). A container should be **stateless**; state lives in
   Postgres.
2. **No writable local disk assumptions.** Deep Agents' `FilesystemBackend(root_dir=HERE)` writes a
   real `report.md` to disk — fine on a laptop, wrong on an ephemeral container. Route file output to
   a `StoreBackend` / object store / Context Hub instead (the `CompositeBackend` in
   `04-deepagents/agent.py` already shows the routing seam).
3. **Secrets as env/secret-manager, never in the image or `.env` baked into a layer.** Every
   `agent.py` calls `load_dotenv()` for local dev; in a container, inject the vars at runtime.
4. **`langgraph.json` `env` path.** The demo files use `"env": "../.env"` (repo-root). In a container
   that relative path won't exist — set the vars as real env vars and drop/adjust that key.
5. **Pin versions.** `requirements.txt` uses `>=` for the workshop; pin exact versions for
   reproducible images (note the warning in it: `fleet-deepagents-export` must be `>=0.0.1`, since a
   `>=0.1` pin installs nothing).

---

## 5. "What's the vendor lock-in in each one?"

Think of lock-in along three independent axes: **model**, **runtime/API**, and
**infrastructure/observability**. A framework can be open on one and sticky on another.

### Google ADK — *sticky toward Google*
- **Model:** Gemini-first. Other models only via the LiteLLM shim → real but second-class.
- **Runtime/API:** `Runner`, `SessionService`, `types.Content`/`google.genai`, the event-stream loop,
  `Workflow` edges — all ADK idioms. Your *tool function* and *prompt* port out trivially; the
  orchestration code does not.
- **Infra:** deploy is polished for Vertex Agent Engine / Cloud Run; runnable elsewhere but you give
  up the managed niceties. **Highest gravitational pull toward one cloud.**

### Google Agents CLI — *locks you into ADK conventions*
It's tooling, not a runtime, so the lock-in *is* ADK's, plus the project layout/skills it imposes on
your coding agent. The generated app is plain ADK — you can keep it and throw the CLI away.

### LangGraph — *open on model & deploy, sticky on the graph API*
- **Model/infra:** low lock-in — provider-agnostic, and the Agent Server is open-source so you can
  self-host with zero LangChain-cloud dependency.
- **Runtime/API:** your application logic *is* the graph (`StateGraph`, channels, reducers like
  `add_messages`, checkpointers, conditional edges). Migrating off LangGraph = rewriting the
  orchestration. That's the price of "you own the loop."
- Tracing defaults to LangSmith but is entirely optional (it's just env vars).

### Deep Agents — *highest conceptual lock-in, but escape hatch downward*
- The whole value is the **auto-composed middleware stack** (planning, filesystem, subagents,
  summarization, memory, skills) — that abstraction is deepagents-specific, as are the `AGENTS.md`
  convention, `deepagents.toml`, the skills `SKILL.md` format, and the backend routing.
- **But:** it's open-source and *built on LangGraph*, so the escape hatch is "drop down to LangGraph"
  rather than "rewrite from scratch." Model-agnostic like LangGraph.
- The optional **Context Hub** and **Fleet export-to-code** features tie to LangSmith (see
  `06-langsmith/deploy/fleet_export_template/`) — opt-in, off by default.

### Agno — *moderate API lock-in, minimal infra lock-in*
- **Model:** agnostic (swap one import).
- **Runtime/API:** `Agent`/`Team`/`Workflow`/`AgentOS` are Agno-specific; porting means rewriting.
- **Infra:** *the standout* — AgentOS runs entirely in **your** cloud on **your** DB; the hosted
  control plane only connects in. No data-residency or hosted-runtime lock-in.

### LangSmith — *this is the lock-in to reason about deliberately*
It's a proprietary SaaS for traces, datasets, evals, and (for LangGraph/Deep Agents) deployment.
Mitigations baked into the design:
- **OpenTelemetry**: ADK and Agno emit OTel, so you can send those traces to Langfuse / Phoenix /
  Grafana / any OTel collector instead.
- **Self-hosting**: an enterprise on-prem tier exists.
- **Export-to-code**: Fleet lets you take a visually-built agent and *own the code locally*
  (`fleet_export_template/`), which is itself an anti-lock-in feature.

**Portable-by-construction (the good news):** in this repo the *exact same* `web_search` function
body appears in all five agents. Tool functions, system prompts, model identifiers, and your eval
datasets move between frameworks with near-zero friction. Lock-in is concentrated in the orchestration
glue and the persistence/observability backends — plan your abstraction boundaries there.

---

## 6. "How do I move persistence/memory to production?"

The demos all use *in-memory* or *local* persistence so they run offline. Every one swaps to a real
database by **changing the backend object, not the agent code** — that's the whole point of the
"choose a backend, don't build one" lesson in `SESSION.md`.

| Framework | Demo (ephemeral) | Production (durable) | What changes |
|---|---|---|---|
| **ADK** | `InMemorySessionService()` | `DatabaseSessionService(db_url=...)` or `VertexAiSessionService(...)` | the `session_service=` argument to `Runner` |
| **LangGraph** | `InMemorySaver()` (short-term) + `InMemoryStore()` (long-term) | `PostgresSaver` / `SqliteSaver` + `PostgresStore` | the `checkpointer=` / `store=` objects |
| **Deep Agents** | `InMemoryStore()` + `FilesystemBackend` | `PostgresStore` (cross-thread memory) + object-store/Context Hub backend | the `store=` and `backend=` arguments |
| **Agno** | `SqliteDb(db_file="tmp/agno.db")` | `PostgresDb(db_url=...)` | the `db=` argument |

Two memory *kinds* recur (from the foundations plate): **short-term** = thread-scoped checkpoint
(keyed by `thread_id`/`session_id`, survives crashes, enables resume/HITL); **long-term** =
namespaced cross-thread/-user store (durable facts about the user — "Alice prefers short bullets").
The demo proves long-term memory in Deep Agents by recalling Alice across two different `thread_id`s
that share only the `store`. In prod, both kinds just point at Postgres.

---

## 7. "How do I change the *architecture* — and which pieces move?"

This is where the frameworks genuinely diverge. Below: what it takes in each to evolve from
*single agent + one tool* (where the demo starts) toward more complex shapes. Map this onto the Part
II taxonomy from `SESSION.md` (prompt-chaining, routing, parallel, orchestrator-workers,
evaluator-optimizer; ReAct, reflection, plan-execute, supervisor).

### Google ADK — *restructure the agent tree + Workflow edges*
The unit is the `LlmAgent`; you compose with three agent types (LLM agents that think, **Workflow**
agents that orchestrate, **Custom** agents you subclass).
- **Add a tool:** append to `tools=[...]`. (Done.)
- **Single → prompt-chain:** wrap agents in a `Workflow` with sequential `edges` — exactly the
  `researcher → summarizer` pipeline in `01-google-adk/research_agent/agent.py`
  (`edges=[("START", researcher, summarizer)]`).
- **Routing / parallel:** more `Workflow` edges (conditional/fan-out), or give an `LlmAgent`
  `sub_agents=[...]` so the model *delegates* (LLM-directed transfer) instead of a fixed path.
- **Multi-agent supervisor:** an `LlmAgent` with `sub_agents`; `name`/`description` on each child is
  how the parent decides who to hand off to (that's why they matter).
- **What stays put:** the `Runner`, the `SessionService`, the event loop. You reshape the *agent
  graph*; the driver is unchanged.

### LangGraph — *graph surgery, everything explicit*
Architecture **is** nodes + edges over state, so changes are direct and visible.
- **Add a tool:** add to `TOOLS`, `llm.bind_tools(TOOLS)`. (The schema-attach.)
- **Add a step / router:** add a node function + a `add_conditional_edges(...)` — the
  `should_continue` router in the file is the template; return the name of the next node.
- **Reflection / evaluator-optimizer:** add a "critique" node and loop its edge back.
- **Multi-agent:** each agent is a node/subgraph; a supervisor node routes between them via a
  conditional edge.
- **Memory:** add `checkpointer=` (short) and/or `store=` (long) at `.compile()`.
- **Trade-off:** most pieces to wire, but they're *all in one file you control* — nothing hidden.
  This is the "maximum control" end of the spectrum.

### Deep Agents — *mostly arguments, until you outgrow the harness*
Because the harness auto-composes middleware, most architecture changes are **config, not wiring**
(`create_deep_agent(...)` in `04-deepagents/agent.py`):
- **Add a tool:** `tools=[...]`.
- **Planning:** already on (`TodoListMiddleware` / `write_todos`) — nothing to do.
- **Add a worker (orchestrator-workers):** append a subagent **dict** to `subagents=[...]` (name +
  description + system_prompt + its own tools). It runs in an isolated context via the `task` tool.
- **Add a skill:** drop a `<skill>/SKILL.md`, add the dir to `skills=[...]` (progressive disclosure).
- **Add memory:** `memory=[...]` + `store=`.
- **Add human-in-the-loop:** `interrupt_on={"write_file": True}` (the commented line in the file).
- **Add custom behavior:** pass your own `middleware=[...]`.
- **Escape hatch:** when the harness can't express what you need, drop to raw LangGraph — it's the
  same graph underneath. You move *fewest pieces* here, at the cost of conceptual lock-in (§5).

### Agno — *compose up: Agent → Team → Workflow; persistence is constructor args*
- **Add a tool:** `tools=[...]`.
- **Add persistence/memory/RAG:** `db=`, `enable_user_memories=True`, `knowledge=...` — keyword
  arguments, not plumbing (the headline of `05-agno`).
- **Multi-agent:** wrap agents in a `Team(members=[...])`.
- **Deterministic pipeline:** an Agno `Workflow` of steps.
- **Serve more agents:** `AgentOS(agents=[a, b, c])`.
- **What stays put:** the AgentOS runtime — add agents/teams to it without touching serving code.

**Cross-framework summary — "pieces that move when architecture changes":**

| Change | ADK | LangGraph | Deep Agents | Agno |
|---|---|---|---|---|
| Add a tool | `tools=[]` | `TOOLS` + `bind_tools` | `tools=[]` | `tools=[]` |
| Add a fixed pipeline | `Workflow` edges | nodes + edges | (mostly built-in) | `Workflow`/steps |
| Add a worker/subagent | `sub_agents=[]` | node/subgraph + router | `subagents=[dict]` | `Team(members=[])` |
| Add planning | (build it) | (build it) | built-in | (build it) |
| Add HITL | callbacks | `interrupt()` | `interrupt_on=` | (build it) |
| Add memory | `SessionService` | `checkpointer`/`store` | `memory=`+`store=` | `db=`+`enable_user_memories=` |

---

## 8. "How do tools work, and can I move them between frameworks?"

Yes — tools are the **most portable** thing here. The session's foundation plate: *the function IS
the tool.* You write a typed, docstring'd Python function; the framework reads the signature +
docstring, generates the JSON schema, attaches it to the model, parses the model's call, runs your
function, and loops. You write **zero schema**.

The only difference is the wrapper idiom:
- **ADK:** bare function in `tools=[web_search]` → auto-wrapped as a `FunctionTool`.
- **LangGraph / Deep Agents / LangSmith demo:** `@tool` decorator (LangChain), or the prebuilt
  `TavilySearch`.
- **Agno:** bare function in `tools=[web_search]`.

That's why the *identical* `web_search` body appears in all five `agent.py` files. To move a tool, you
copy the function and change at most the wrapper line. For production tools: add timeouts/retries
(the ADK scaffold uses `HttpRetryOptions(attempts=3)`), handle errors gracefully (every `web_search`
here catches exceptions and returns a string rather than throwing), and sandbox anything that
executes untrusted input.

---

## 9. "How do I observe and evaluate it in production?"

- **Tracing:** LangSmith is framework-agnostic (`06-langsmith/trace_demo.py`). LangChain-family
  (LangGraph, Deep Agents) traces automatically from two env vars; ADK and Agno stream in over
  **OpenTelemetry** — which also means you can send them to Langfuse / Arize Phoenix / OpenLLMetry /
  any OTel backend if you'd rather not use LangSmith.
- **Evaluation:** `06-langsmith/evaluate_demo.py` is the pattern — a **dataset** of examples, your
  agent as the **target**, **evaluators** (a cheap heuristic *and* an LLM-as-judge), and an
  **experiment** you diff across prompt/model changes. Signature is the current
  `(inputs, outputs, reference_outputs)`. ADK also ships its own eval (`adk eval` + `.evalset.json`,
  visible in `02-google-agents-cli/research-agent/`); Agno has eval support too.
- **Feedback/monitoring:** `06-langsmith/feedback_monitoring.py` — tag/metadata an invoke,
  `list_runs(filter=...)`, `create_feedback(...)`, and `tracing_context(enabled=False)` to skip
  tracing for test runs.
- **The discipline:** wire eval *before* you tune. When you switch models (§2) or change architecture
  (§7), re-run the experiment so "it feels better" becomes a measured diff.

---

## 10. "What about cost, latency, and safety in production?"

- **Model choice dominates cost & latency.** A flash/mini model is cheap and fast; switching is one
  line (§2). Re-evaluate on switch.
- **Architecture multiplies tokens.** Multi-agent / subagents run isolated context windows — cleaner
  results, but more tokens. Anthropic's rule (in `SESSION.md`): *start with a workflow; add agent
  autonomy only when a fixed path genuinely can't express the task.* Fixed workflows are cheaper and
  more predictable than autonomous loops.
- **Deep Agents includes cost/robustness middleware for free:** auto-summarization near the context
  limit, prompt caching, tool-call repair, and O(N²)→O(N) checkpointing — engineering you'd otherwise
  build yourself.
- **Safety / human-in-the-loop:** Deep Agents `interrupt_on={...}` (durable HITL — pause for approval
  before a consequential tool call), LangGraph's `interrupt()` primitive, ADK callbacks/guardrails.
  Any tool runs real code — sandbox untrusted execution; the demo's read-only `web_search` doesn't
  need it, but a `write_file`/shell tool does.
- **Secrets & data residency:** keep keys in a secret manager (§4); if data residency matters, note
  that **Agno** (your cloud, your DB) and **self-hosted LangSmith/LangGraph** keep data in your
  perimeter, while Vertex Agent Engine and LangSmith SaaS are managed.

---

## 11. "So which one do I actually pick?"

They're not competitors — they're points on **one axis** from "maximum control" to
"batteries-included" (the spectrum plate):

- **LangGraph** — when you want to *own the loop*: custom control flow, you'll inspect/shape every
  edge, you want the OSS server with no hosted dependency. Most wiring, most control.
- **Deep Agents** — when you want the loop to already *be* a production harness: planning, subagents,
  filesystem, memory, summarization out of the box, with a drop-to-LangGraph escape hatch. Climax of
  the session for a reason.
- **Google ADK** — when you're Gemini/GCP-centric and want a code-first, Vertex-native path
  (+ Agents CLI for scaffolding, tests, evals, deploy).
- **Agno** — when you want the fastest path to a *running agent with memory in your own infra*:
  persistence is constructor args, AgentOS is a FastAPI app in your cloud, lowest infra lock-in.
- **LangSmith** — orthogonal: whichever you pick, trace and evaluate it here (or via OTel elsewhere).

**The one sentence to leave with:** the agent (tool, prompt, model) is portable; the *runtime,
persistence, and observability plumbing* is what you're really choosing — so decide based on how much
of that plumbing you want to own vs. inherit, and where you need the data to live.

---
---

# Part 2 — more questions attendees ask

*The first eleven answer the "demo → production" arc. These cover everything else that comes up once
people start imagining their own use case. Facts about the broader 2026 ecosystem are sourced at the
bottom (§30); everything about this repo is grounded in its code.*

---

## 12. "Can I plug in MCP servers / tools?"

**Yes, in all of them — MCP (Model Context Protocol, Anthropic's open standard for tool servers) is
near-universal by 2026.** MCP is to *tools* what these frameworks are to *loops*: instead of writing a
`web_search` function, you point the agent at a running MCP server and inherit its tools.

- **Google ADK** — built-in MCP support *both directions*: an ADK agent can be an **MCP client**
  (consume external MCP toolservers), and you can **expose ADK tools as an MCP server** for other
  agents. Add MCP tools alongside your `tools=[...]`.
- **LangGraph / Deep Agents** — via the `langchain-mcp-adapters` package: load an MCP server's tools
  as LangChain tools, then pass them into `create_agent` / `create_deep_agent` exactly like the local
  `web_search`. (Deep Agents inherits this since it's LangGraph underneath.)
- **Agno** — has an `MCPTools` integration; attach an MCP server and its tools join `tools=[...]`.

**Why it matters for lock-in:** MCP collapses the cost of moving tool integrations *between*
frameworks. A tool exposed over MCP works for an ADK agent, a LangGraph agent, and an Agno agent
unchanged — so the tool layer becomes portable infrastructure, not framework-specific code. The
trade-off vs. the in-process `web_search` in this repo: an MCP tool is a separate process/network hop
(more moving parts, latency, another thing to deploy and secure), whereas the demo's function tool is
a zero-infra import.

---

## 13. "Can agents built in *different* frameworks talk to each other?"

Yes — this is what the **A2A (Agent2Agent) protocol** is for. Originally from Google, now donated to
the **Linux Foundation** and Apache-2.0 licensed, A2A is an open HTTP standard that lets independent
agents discover each other's declared capabilities and exchange tasks/context **without exposing
their internal logic, memory, or tools**.

- A LangGraph agent, an Agno agent, and a Google ADK agent can collaborate over A2A even though
  they're different runtimes.
- ADK ships A2A support natively; the others integrate via A2A server/client libraries.
- **Mental model:** **MCP connects an agent to its tools; A2A connects an agent to other agents.**
  They're complementary, not competing.

So "which framework?" stops being all-or-nothing: you can build the research assistant in Deep Agents,
wrap a Gemini-native sub-task in ADK, and have them cooperate over A2A — each playing to its strength.
In *this* repo we instead show in-runtime composition (ADK `Workflow`, Deep Agents `subagents`, Agno
`Team`); A2A is the cross-runtime version of the same idea.

---

## 14. "How do I stream the response to a web UI (not just print to a terminal)?"

Every framework streams; the demos just print the final answer for simplicity. In production you push
incremental events to the browser over **SSE (Server-Sent Events)** or WebSockets.

- **LangGraph / Deep Agents** — `graph.stream(..., stream_mode=[...])` emits three useful event
  kinds you can combine: `"messages"` (token-by-token LLM output), `"updates"` (node-level progress,
  e.g. "calling web_search"), and `"custom"` (your own status messages). Map each to a UI affordance —
  tokens append to the chat bubble, updates drive a progress indicator, tool calls log to a debug
  panel. The `langgraph dev`/Platform server already exposes this as an SSE API; frontend kits like
  **AG-UI / CopilotKit** wire it to React out of the box.
- **Agno** — AgentOS endpoints stream; `agent.run(..., stream=True)` / `arun` yield chunks you relay
  over SSE from your FastAPI app.
- **ADK** — `runner.run_async(...)` is already an async event stream (the demo just keeps the final
  one); forward the intermediate events to the client. ADK uniquely also supports **bidirectional
  audio/video streaming** via the Gemini Live API for voice agents.
- **Production gotcha:** behind nginx or a cloud load balancer, SSE can arrive in one batch at the end
  due to proxy buffering. Disable `proxy_buffering` / set `X-Accel-Buffering: no` and check your LB
  settings.

---

## 15. "How do these scale? Async, concurrency, and per-agent overhead"

- **Async first.** ADK is async-native (`run_async`); LangGraph/Deep Agents expose `ainvoke`/`astream`;
  Agno has `arun`. Use the async paths under load so one process handles many concurrent requests
  while waiting on model/tool I/O.
- **Stateless workers + shared DB.** The scaling pattern is the same for all: run N stateless
  replicas behind a load balancer, keep all session/memory state in a shared Postgres (§6). Don't pin
  a user to a pod; let any replica resume a `thread_id`/`session_id` from the DB.
- **Per-agent instantiation cost.** This is **Agno's headline benchmark**: it advertises agent
  creation in microseconds and a few KiB of memory — its docs claim roughly **~10,000× faster
  instantiation and ~50× less memory than LangGraph** (vendor benchmark, M-series Mac, isolated agent
  code). It matters specifically when you spin up *a fresh agent per request* at high volume. If
  instead you build the agent once at startup and reuse it (as you typically would), the difference is
  far less visible — but it's a real reason Agno markets itself for "high-throughput agent swarms."
- **The model is still the bottleneck.** Framework overhead is micro/milliseconds; an LLM call is
  hundreds of ms to seconds. Optimize prompt size, caching, and model choice before framework choice.

---

## 16. "How do I handle multiple users / tenants safely?"

The frameworks give you the *scoping primitives*; tenant isolation is your responsibility on top.

- **Per-user/session scoping is built in:** ADK `user_id` + `session_id`; LangGraph/Deep Agents
  `thread_id` (+ a namespaced `store` for long-term memory); Agno `user_id` + `session_id`. The demos
  already pass these (`"alice"`, `"session-1"`). Two users with different ids never see each other's
  short-term state.
- **Hard tenant boundaries are on you.** Treat tenant as a hard partition: scope the **store
  namespace** by tenant, and for high-risk tenants consider a dedicated database/schema rather than a
  shared one. The three classic production incidents are *parameter injection via the message payload,
  token reuse across tenants, and stale in-memory id→tenant mappings* — never trust a tenant id that
  came from the user's message; derive it from the authenticated session.
- **Per-user credentials / tools.** If a tool acts on behalf of the user (their Salesforce, their
  Gmail), you need per-user OAuth tokens, not one shared API key — store them short-lived, scoped to
  the tenant, and inject at call time. The shared `TAVILY_API_KEY` in this repo is the *opposite* case
  (one app-level key for a read-only public search) — fine to share.
- **Don't put secrets in the prompt or the checkpoint.** Memory is persisted; treat it as a place PII
  can leak into. Redact before writing.

---

## 17. "How do I add RAG / a knowledge base / a vector DB?"

Two routes, and you'll usually combine them:

1. **RAG as a tool.** Wrap your retriever as a function tool (`def search_docs(query) -> str`) exactly
   like `web_search`, and the agent calls it when it needs your private corpus. Works identically in
   **all** frameworks because it's just another tool — the most portable approach.
2. **RAG as a first-class layer (Agno).** Agno treats knowledge as a constructor argument:
   `knowledge=...` is the third persistence layer alongside `db=` and `enable_user_memories=` (noted
   but not demoed in `05-agno`). It wires a vector store + retrieval for you.

- **LangGraph/Deep Agents** lean on the LangChain ecosystem (retrievers, vector stores like pgvector,
  Pinecone, Weaviate, Chroma) — turn a retriever into a tool or a graph node.
- **ADK** has built-in retrieval tools and Vertex AI Search / RAG Engine integration if you're on GCP.
- **Quality tip from the ecosystem:** RAG ≠ correctness. Add a *grounding/hallucination check* (does
  the answer actually follow from the retrieved context?) and evaluate it with the LangSmith eval loop
  (§9). "It retrieved something" is not "it answered correctly."

---

## 18. "Can I force structured / JSON output?"

Yes — don't parse free text, ask the model for a schema.

- **LangGraph / Deep Agents** — `.with_structured_output(MyPydanticModel)` on the model, or a
  `response_format`; you get back a validated Pydantic object. Deep Agents can also keep structured
  state in its filesystem/state.
- **ADK** — set `output_schema` on the agent (a Pydantic/JSON schema) for structured responses.
- **Agno** — pass a `response_model` (Pydantic) to the agent and it returns a typed object.
- **Belt-and-suspenders:** even with structured output, validate on your side (Pydantic does this),
  and consider a guardrails layer (§19) for the cases the model still gets wrong. Tool *arguments* are
  already schema-validated for free — that's the JSON-schema generation from the foundation plate.

---

## 19. "How do I add guardrails — content safety, PII, prompt-injection?"

The frameworks give hooks; the policies are yours (or a dedicated guardrails library's).

- **Where to hook:** LangGraph adds guardrail **nodes**/middleware (validate input before the model,
  validate output before returning); Deep Agents takes custom **`middleware=[...]`** that wraps the
  loop; ADK has **callbacks** (before/after model and tool); Agno supports pre/post hooks.
- **What to enforce:** block prompt-injection patterns, redact PII before it's persisted to memory,
  constrain output format, and add a **hallucination/grounding check** for RAG answers.
- **Tiered model:** cheap deterministic checks first (regex/allow-lists/PII scrubbers), then an
  LLM-based judge for nuance, then **human-in-the-loop** for the consequential step (the travel-agent
  rule: search freely, but *pause for confirmation before booking or paying*). That HITL pause is
  Deep Agents `interrupt_on={...}` / LangGraph `interrupt()` from §10.
- Dedicated libraries (Guardrails AI, NeMo Guardrails, etc.) drop in as a middleware/validation layer
  if you don't want to hand-roll it.

---

## 20. "Can I run open-source / local models (Ollama, vLLM)?"

Yes — anything that supports tool-calling works.

- **Deep Agents (and LangGraph)** — explicitly support frontier APIs (OpenAI/Anthropic/Google),
  open-weight models on providers like Fireworks/Baseten, **and self-hosted via Ollama, vLLM, or
  llama.cpp**. Point the model string/object at your local endpoint.
- **Agno** — has an Ollama model class; swap the import like any other provider.
- **ADK** — via the LiteLLM bridge you can target Ollama/local OpenAI-compatible servers.
- **The one hard requirement:** the model must reliably do **function/tool calling** — that's the
  whole loop. Small local models vary here; re-run the eval (§9) before trusting one in production.
  Local models also remove the per-token cost and keep data on-prem (relevant for §16/§26).

---

## 21. "How do I test an agent? (it's non-deterministic...)"

Test in layers — don't try to assert on exact model prose.

- **Tools are ordinary functions** → unit-test `web_search` (and your real tools) directly with
  normal pytest; mock the network. This is the most valuable and easiest test surface.
- **Deterministic graph structure** → LangGraph/Deep Agents let you assert the graph compiles and that
  given a *mocked* model returning a tool call, the loop routes to the tool node. Mock the LLM to make
  the path deterministic.
- **Behavioral / eval tests** → use the **LangSmith dataset + evaluators** pattern
  (`06-langsmith/evaluate_demo.py`) as your "integration test": a fixed set of questions, scored by a
  heuristic + LLM-judge, run in CI. You assert on *scores crossing a threshold*, not exact strings.
  **ADK ships its own eval** too — `adk eval` against an `.evalset.json` (see
  `02-google-agents-cli/research-agent/`), runnable in CI.
- **Regression discipline:** every prompt/model/architecture change re-runs the eval; LangSmith diffs
  experiments so you catch silent regressions.

---

## 22. "What about errors, retries, rate limits, and runaway loops?"

- **Model/tool errors & rate limits:** add retries at the model layer (ADK's scaffold already uses
  `HttpRetryOptions(attempts=3)`; LangChain models take `max_retries`/backoff; Agno configures retries
  on the model). Make tools fail *soft* — every `web_search` in this repo catches exceptions and
  returns a string instead of throwing, so one flaky call doesn't kill the run.
- **Runaway loops (the agent keeps calling tools forever):** cap iterations. LangGraph has a
  `recursion_limit` on the graph; ADK/Agno have max-step/iteration controls. Deep Agents' planning +
  summarization naturally bound long runs, but still set a ceiling.
- **Durability:** because state is checkpointed (§6), a crash mid-run can **resume** from the last
  checkpoint rather than restart — that's the same mechanism as memory and HITL, for free in
  LangGraph/Deep Agents (checkpointer) and ADK (SessionService).
- **Timeouts & budgets:** wrap calls with timeouts, and consider a per-request token budget so a
  pathological run can't rack up unbounded cost.

---

## 23. "What about long-running or background jobs?"

Agent runs can take minutes (many tool calls, big research). Don't block an HTTP request on them.

- **Pattern:** kick off the run as a background task, return a job id, stream progress over SSE (§14),
  and let the client poll/subscribe. Because runs are checkpointed, the work survives a worker restart
  and resumes.
- **LangGraph Platform / the Agent Server** provides durable background runs, a task queue, and
  cron/scheduled runs as managed features — the most turnkey here. Self-hosted, you put the graph
  behind your own queue (Celery/RQ/Arq).
- **ADK** on Vertex Agent Engine gets a managed long-running runtime; on Cloud Run, use Cloud Tasks.
- **Agno** runs as your FastAPI app, so you use your normal background-job stack (the run history in
  its DB gives you status out of the box).
- **HITL is the extreme case of long-running:** an agent that pauses for human approval may wait hours.
  The checkpoint persists the paused state; resume when the human responds.

---

## 24. "How do I version and roll back prompts / agents?"

- **Treat the agent as code.** The system prompt lives in a file you can diff — `04-deepagents` reads
  it from `AGENTS.md`; ADK/LangGraph/Agno have it inline. Version it in git like anything else, and
  deploy via your normal CI/CD.
- **Prompt registries:** LangSmith Hub stores/versions prompts; Deep Agents' optional **Context Hub**
  makes *every file write a commit* (commit-hash versioned `report.md`, diff/rollback in LangSmith —
  see `04-deepagents/README.md` and the `USE_CONTEXT_HUB` flag). The **Fleet export-to-code** flow
  (`06-langsmith/deploy/fleet_export_template/`) lets you take a visually-built agent and own/version
  the code locally.
- **Deployments are versioned/rollback-able** on LangGraph Platform and Vertex Agent Engine; for
  self-host it's whatever your container registry + orchestrator give you (pin image tags, roll back
  the deployment).
- **Tie versions to evals:** stamp each eval experiment with the prompt/model version so you can prove
  which version scored better before promoting it.

---

## 25. "What are the licenses, and how mature are these?"

*(Verify against each repo before relying on it — licenses change.)*

- **Google ADK** — open source, **Apache 2.0**; reached **1.0 GA** across Python, Go, Java, and
  TypeScript. Backed by Google, Vertex-integrated.
- **LangGraph** (the library) — open source (**MIT**); huge adoption. **LangGraph Platform** and
  **LangSmith** are commercial products (LangSmith is SaaS with a self-host tier).
- **Deep Agents** — open source (**MIT**), by LangChain, built on LangGraph; newer (0.x) but moving
  fast and the basis of this workshop's "production-grade" argument.
- **Agno** — open source; markets itself on performance ("Agent OS"). Check the repo for the exact
  license/version before shipping.
- **A2A protocol** — Apache 2.0, under the **Linux Foundation**.
- **Maturity read:** LangGraph is the most battle-tested for complex control flow + observability; ADK
  is enterprise/Gemini-native and now GA; Agno is the lightweight high-throughput option; Deep Agents
  is the newest but inherits LangGraph's durability. None of these is a toy — but pin versions and
  watch changelogs (this repo already documents several breaking-change gotchas: ADK 2.x `Workflow`
  replacing `SequentialAgent`, LangGraph `create_agent` replacing `create_react_agent`).

---

## 26. "Does my data get sent anywhere / used to train models?"

- **The model provider sees your prompts.** With OpenAI/Anthropic/Google APIs, your inputs go to them.
  Enterprise/API tiers generally **do not train on your data** by default, but confirm the specific
  terms (and use Vertex/Azure/Bedrock private deployments, or **local models via Ollama/vLLM (§20)**,
  if data must not leave your perimeter).
- **The framework itself** mostly runs in your process — **Agno** explicitly keeps everything in your
  cloud/DB (the control plane only connects in; "nothing leaves your cloud"). ADK/LangGraph/Deep
  Agents embedded in your app likewise don't phone home.
- **Observability is the exception to watch:** LangSmith SaaS receives full traces — prompts, tool
  I/O, outputs. If that's sensitive, self-host LangSmith or send traces to a self-hosted OTel backend
  (ADK/Agno emit OpenTelemetry; §9). Tracing is opt-in via env vars, so it's off unless you turn it on.
- **Memory persists data by design** — scrub PII before writing to the store (§16/§19).

---

## 27. "How hard is it to migrate from one framework to another later?"

Map it back to the three lock-in axes (§5):

- **Trivial to move:** the tool functions, the system prompt text, the model identifier, and your eval
  datasets. These are framework-neutral assets — guard them as such (keep prompts in files, tools as
  plain functions).
- **Real work:** the **orchestration** (the graph/Workflow/Team wiring) and the **persistence/
  observability** backends. A LangGraph graph and an ADK `Workflow` express the same shapes but in
  different code; rewriting that is the bulk of a migration.
- **Easiest migration path:** Deep Agents → LangGraph (same runtime underneath — you're just removing
  abstraction). Hardest: anything → ADK if you depend on Gemini-native features, or off LangGraph if
  you wrote a lot of custom graph logic.
- **Don't migrate — bridge.** Often the right answer is interop, not rewrite: keep each agent where it
  fits and connect them over **A2A** (§13), or share tools over **MCP** (§12). This repo even bridges
  *runtimes* — `deploy/adk-on-langsmith/` wraps an ADK `Runner` as a LangGraph graph so it deploys on
  LangSmith without a rewrite.

---

## 28. "Multimodal, voice, images?"

- **ADK is the standout** — native **bidirectional audio/video streaming via the Gemini Live API**,
  which most frameworks don't match. Best pick for voice agents / live multimodal.
- **LangGraph/Deep Agents/Agno** handle multimodal **inputs** (images, audio, documents) to the extent
  the underlying model does — pass image parts in the message; the graph/loop is unchanged. Agno
  brands itself as multimodal-capable.
- The research-assistant demo is text-only, but nothing in the loop is text-specific — swap the model
  for a multimodal one and feed richer message parts.

---

## 29. "When should I *not* use a framework at all?"

Honest answer, and it's in the spirit of the session's "reach for the simplest thing" rule:

- If your task is **a single LLM call with no tools and no memory**, you don't need any of this — call
  the provider SDK directly.
- If it's **one tool and one turn**, a 20-line hand-written loop (reason → call tool → answer) is
  fine, and you'll understand every line (that's literally what LangGraph "view A" exposes).
- **Reach for a framework when** you need the loop *plus* the plumbing: durable memory, streaming,
  human-in-the-loop, multi-agent, observability, deployment, summarization, retries. That plumbing is
  exactly what you'd otherwise build and maintain yourself — which is the whole "Deep Agents is
  production-grade" argument: one `create_deep_agent(...)` call vs. months of harness engineering.
- **Start with a workflow, add agent autonomy only when a fixed path can't express the task** — fewer
  moving parts, cheaper, more testable.

---

## 30. Sources for the ecosystem facts in Part 2

Repo-specific answers come from the code; the broader 2026 ecosystem claims above (MCP/A2A adoption,
streaming patterns, Agno's performance benchmarks, local-model support, multi-tenancy practice) draw
on:

- Google ADK ↔ MCP/A2A, ADK 1.0 GA — [n1n.ai: ADK 1.0 & A2A](https://explore.n1n.ai/blog/google-adk-1-0-a2a-protocol-multi-agent-standard-2026-05-04), [ZenML: ADK vs LangGraph](https://www.zenml.io/blog/google-adk-vs-langgraph)
- A2A protocol (Linux Foundation, Apache 2.0, cross-framework) — [a2a-protocol.org](https://a2a-protocol.org/latest/), [agent2agent.info](https://agent2agent.info/docs/topics/what-is-a2a/), [Cohorte: A2A](https://cohorte.co/blog/googles-agent2agent-a2a-protocol-a-new-era-of-ai-agent-interoperability)
- LangGraph streaming / SSE / AG-UI — [LangChain streaming docs](https://docs.langchain.com/oss/python/langgraph/streaming), [CopilotKit: AG-UI + LangGraph](https://www.copilotkit.ai/blog/how-to-add-a-frontend-to-any-langgraph-agent-using-ag-ui-protocol), [SSE with FastAPI + React](https://www.softgrade.org/sse-with-fastapi-react-langgraph/)
- Agno performance benchmarks / multimodal — [Agno performance docs](https://docs.agno.com/get-started/performance), [ZenML: Agno vs LangGraph](https://www.zenml.io/blog/agno-vs-langgraph)
- ADK multimodal/streaming & production comparison — [ZenML: ADK vs LangGraph](https://www.zenml.io/blog/google-adk-vs-langgraph), [DEV: ADK vs LangGraph](https://dev.to/daathwi/google-adk-vs-langgraph-the-definitive-comparison-for-agent-builders-jjm)
- Deep Agents local/open models & license — [langchain-ai/deepagents (GitHub)](https://github.com/langchain-ai/deepagents), [deepagents quickstart](https://docs.langchain.com/oss/python/deepagents/quickstart)
- Guardrails / RAG grounding / HITL — [Galileo: agent guardrails](https://galileo.ai/blog/best-ai-agent-guardrails-solutions), [Meilisearch: RAG guardrails](https://www.meilisearch.com/blog/rag-guardrails)
- Multi-tenancy / per-user auth — [Scalekit: access control for multi-tenant agents](https://www.scalekit.com/blog/access-control-multi-tenant-ai-agents), [Nango: securing agent API auth](https://nango.dev/blog/guide-to-secure-ai-agent-api-authentication/)

*Vendor benchmarks (e.g. Agno's instantiation/memory multiples) are the vendor's own numbers — treat
as directional, and measure on your own workload before deciding.*
