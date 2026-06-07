# Deployment & observability — phase by phase (read-aloud, no code)

> Presenter notes. How each framework goes from a script to a running service, and how all five
> report into **LangSmith**. Grounded in official docs (cited at the end).

---

## Phase 0 — Why "deploy" is a real step

▶ **Say:** "A `python agent.py` is a demo. Production needs a *server*: durable conversations
that survive restarts, streaming to a UI, authentication, horizontal scaling, and a place to
store threads. None of that belongs in your script — it belongs in a runtime. Each ecosystem
here has a managed path to that runtime, and that's what 'deploy' means."

The four things a deployment gives you that a script can't:
1. **Durable threads** — conversations persisted server-side, resumable by id.
2. **Streaming runs** — token- and step-streaming over the network.
3. **A real API + auth** — many users, scoped access, rate limits.
4. **Scale and ops** — horizontal scaling, health, and rollout, run for you.

---

## Phase 1 — LangGraph & Deep Agents → LangSmith Deployment

▶ **Say:** "Anything built on LangGraph — and that *includes* Deep Agents, because a Deep Agent
*is* a LangGraph graph — deploys the same way. The product used to be called LangGraph Platform;
as of late 2025 it's **LangSmith Deployment**."

How it works, conceptually:
- You add a small **`langgraph.json`** that declares your graph(s), dependencies, env file, and
  Python version. That one file makes your agent **deployable**.
- You ship it with **one command** (`langgraph deploy`) or **one click** from a connected GitHub
  repo in the LangSmith console.
- You get back a **managed server**: durable threads, streaming, a checkpointer and store,
  an "assistants" API, and autoscaling — none of which you wrote.

There's a deployment shape for every constraint:
- **Self-Hosted Lite** — free, generous limits, runs in your own infra for prototyping.
- **Cloud SaaS** — fully managed inside LangSmith; the one-click path.
- **Bring Your Own Cloud (BYOC)** — control plane in LangSmith, data plane in *your* cloud.
- **Self-Hosted Enterprise** — entirely your infra, for strict environments.

▶ **Say:** "Locally you run the same graph with `langgraph dev`, which also opens **Studio** —
a visual debugger where you watch the graph execute node by node. Same artifact, dev and prod."

---

## Phase 2 — Deep Agents specifically → Managed Deep Agents

▶ **Say:** "Deep Agents gets an even shorter path, purpose-built for it."

- A small CLI — **`deepagents-cli`** — gives you `init`, `dev`, and `deploy`.
- `deploy` ships your agent to **Managed Deep Agents**: a **durable home inside LangSmith** with
  no custom server to stand up — durable threads, streaming, checkpointing, and human-in-the-loop
  built in.
- Crucially, it **keeps the Deep Agents project shape** you already know — `AGENTS.md`, `skills/`,
  `subagents/`, `tools.json` — and **stores and versions those files in LangSmith**. The thing you
  develop locally is the thing that runs in production, versioned.

▶ **Say:** "So the deploy story for the LangChain family is: write a `langgraph.json` (or use the
Deep Agents CLI), run one command, and you have a managed, durable, streaming agent server inside
LangSmith. You did not build a web server."

---

## Phase 3 — Google ADK → Vertex AI, Cloud Run, or GKE

▶ **Say:** "Google's answer is the same idea on Google Cloud, and it's genuinely one line."

`adk deploy` packages your agent, builds a container, and ships it to one of three targets:
- **Vertex AI Agent Engine** — *fully managed*. You define the agent's logic; the platform runs
  the execution, memory, and tool invocation. No servers or containers to manage. This is the
  "I just want it hosted" path.
- **Cloud Run** — serverless containers. `adk deploy` builds the Dockerfile for you from source
  and deploys it; you get a scalable HTTPS endpoint and pay per use.
- **GKE** — full Kubernetes control for teams that need it.

▶ **Say:** "That's why ADK is the easiest *managed* deploy if you're already on Google Cloud:
one command from your agent folder to a hosted Agent Engine endpoint, evals and a Dockerfile
already scaffolded by the CLI."

---

## Phase 4 — Agno → AgentOS, anywhere containers run

▶ **Say:** "Agno deploys itself as a normal web service, so it runs wherever your other services do."

- **AgentOS** wraps your agent in a **FastAPI** application — sessions, memory, run history, and
  audit logs out of the box.
- Because it's just a container, you deploy it **anywhere**: Docker, Railway, AWS, GCP — your
  existing platform and CI/CD, no special runtime required.

▶ **Say:** "Agno's trade is portability over a bespoke managed plane: it's a standard FastAPI
service you own and run on any cloud."

---

## Phase 5 — One pane of glass: everything observes in LangSmith

▶ **Say:** "Here's the unifying point. You can *build* in any of these, and still *observe and
evaluate* all of them in **one** place — LangSmith — because LangSmith's tracing is
framework-agnostic."

- **LangChain / LangGraph / Deep Agents** trace **natively** — set three environment variables
  (`LANGSMITH_TRACING=true`, the API key, a project) and every step shows up. No code change.
- **Google ADK and Agno** stream in over **OpenTelemetry**. Both emit OTEL/OpenInference spans;
  LangSmith exposes an **OTLP endpoint** that ingests them. So an ADK agent on Vertex and an Agno
  agent on Cloud Run land in the *same* LangSmith project as your LangGraph agents.
- Once they're all there, the **evaluation and feedback loop is identical** for every framework —
  datasets, evaluators (heuristic + LLM-as-judge), experiments, and human feedback (Phase 6 of
  the workshop, the `06-langsmith/` folder).

▶ **Say:** "That's the strategic takeaway: pick the *building* framework per problem, but
standardize *observability and evaluation* on LangSmith across all of them. Deploy the
LangChain family inside LangSmith itself; deploy ADK on Vertex; deploy Agno on any container —
and watch every one of them from a single dashboard."

---

## The mapping (put this on a slide)

| Framework | Native deploy target | Into LangSmith |
|-----------|----------------------|----------------|
| LangGraph | LangSmith Deployment (`langgraph deploy`) | **Native** tracing |
| Deep Agents | Managed Deep Agents (`deepagents-cli deploy`) | **Native** tracing + versioned files |
| Google ADK | Vertex AI Agent Engine / Cloud Run / GKE (`adk deploy`) | via **OpenTelemetry** |
| Agno | AgentOS (FastAPI) on any container host | via **OpenTelemetry** (OpenInference) |
| LangSmith | — (it *is* the platform) | trace · evaluate · monitor · deploy |

---

### Sources (verified June 2026)
- LangGraph Platform → LangSmith Deployment (GA): https://blog.langchain.com/langgraph-platform-ga/
- LangSmith Deployment docs: https://docs.langchain.com/langsmith/deployment
- LangGraph CLI (`langgraph.json`, `deploy`): https://docs.langchain.com/langsmith/cli
- Managed Deep Agents: https://www.langchain.com/blog/introducing-managed-deep-agents
- `deepagents-cli` (init/dev/deploy): https://pypi.org/project/deepagents-cli/
- ADK deploy (Agent Engine): https://google.github.io/adk-docs/deploy/agent-engine/
- ADK deploy (Cloud Run): https://docs.cloud.google.com/run/docs/quickstarts/build-and-deploy/deploy-python-adk-service
- Agno + LangSmith over OpenTelemetry: https://docs.agno.com/observability/langsmith
- LangSmith OpenTelemetry ingestion: https://www.langchain.com/langsmith/observability
