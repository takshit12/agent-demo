# Building AI Agents — the session script

*Read this out loud. It tracks the deck (`diagrams/index-redesign.html`, 26 slides · 9 parts) plate
by plate, then drops into the **real code** in each folder and explains why every import, class, and
decorator is there, then we **run it live** in the framework's own UI.*

**The through-line for the whole session:** every framework today builds the **same thing** — a
**research assistant** that answers questions using a **live web-search tool** (a real `web_search`
backed by Tavily). Identical use case, five times. What changes is the *signature move* each
framework adds on top — its "one step further". That contrast is the whole point: same loop, same
tool, different superpower. Our user across the memory demos is **Alice**, who's researching AI
agent frameworks.

**Three things on screen at once:** the deck plate (the idea), the editor on `agent.py` (the code),
and a terminal (the live run). I'll say "put up the plate", "open the file", "run it" as we go.

**Before we start:** venv active, `.env` filled (`OPENAI_API_KEY`, `GOOGLE_API_KEY`,
`LANGSMITH_API_KEY`, **`TAVILY_API_KEY`** — that last one powers the live web search in *every*
demo).
```bash
source .venv/bin/activate
python -c "import os; from dotenv import load_dotenv; load_dotenv('.env'); [print(k, 'OK' if os.getenv(k) else 'MISSING') for k in ['OPENAI_API_KEY','GOOGLE_API_KEY','LANGSMITH_API_KEY','TAVILY_API_KEY']]"
```

---

# Part I · Foundations

## The agent loop — *deck I · 1/3*

Okay. Before we touch a single framework, I want us to agree on what an agent actually *is*, because
everything else today is a variation on this one picture. Put up the loop.

Strip away the branding and every agent is the same loop. A **user** sends a request. The model
**reasons** — and it makes exactly one of two decisions: answer now, or call a tool. If it calls a
tool, the runtime **acts** (runs the tool), gets back an **observation**, and hands that back to the
model, which reasons *again*. Round and round, until the model stops asking for tools and gives a
**final answer**.

That loop has a name — **ReAct**, Reason + Act. Hold onto it. Planning, memory, multi-agent — every
fancy thing we see today is just a refinement of this loop. So when a framework feels like magic,
it's not; it's this loop with some plumbing pre-built. And the tool in *our* loop is always the same
one: `web_search`. The model reasons, decides it needs current facts, calls `web_search`, reads the
results, and answers with citations.

## Tool-calling, abstracted away — *deck I · 2/3*

Here's the first thing every framework does for you, and it's a big one. Put up the tool-calling plate.

You write a plain, typed Python function with a docstring — like
`def web_search(query: str) -> str`. That's it. You do **not** write a JSON schema. You do **not**
parse the model's response. You do **not** write the loop. The framework does four things behind your
back:

1. It reads your function's **signature and docstring** and **generates a JSON schema** — the exact
   shape the model's API wants ("tools" for OpenAI, "function declarations" for Gemini).
2. It **attaches** that schema to the model on every call (`bind_tools`).
3. When the model replies "call `web_search` with `query='latest AI agent frameworks'`", it **parses
   and validates** that.
4. It **runs** your function, feeds the result back, and **loops**.

So the punchline on this plate: *the function IS the tool.* And it's literally the *same function* in
all five demos — open any `agent.py` and you'll find this exact body:

```python
def web_search(query: str) -> str:
    """Search the web for current information about a query and return the top results."""
    resp = _tavily.search(query, max_results=3, include_answer=True)
    ...
```

Same idea in all three SDKs we'll use — LangChain spells it `@tool`, ADK auto-wraps a bare function
into a `FunctionTool`, Agno just takes `tools=[fn]`. Different words, identical concept. You'll see
all three today, wrapping the *one* `web_search`.

## Memory, abstracted away — *deck I · 3/3*

Last foundation. Agents feel like they "remember" — there's no magic, there's a persistence layer the
framework hands you, and you just choose where it writes. Put up the memory plate.

There are **two different** kinds of memory, and people conflate them:

- **Short-term** — *within one conversation.* The runtime takes a **checkpoint** of the entire state
  after every step, keyed by a **`thread_id`**. Re-run with the same `thread_id` and it resumes where
  it left off. That one mechanism gives you three things at once: the agent remembers earlier turns,
  human-in-the-loop can pause and resume, and the agent survives a crash. And because it's an
  interface, you swap in-memory → SQLite → Postgres without touching agent code.
- **Long-term** — *across conversations and users.* A separate, **namespaced store** for durable
  facts — "Alice prefers short bulleted answers", her recurring research topics — surviving across
  threads and even process restarts.

Every framework ships both, and you'll watch each one demonstrate it with **Alice**: LangGraph calls
them **checkpointer + store**; Deep Agents routes paths through **State/Filesystem → Store** backends;
ADK has a **SessionService**; Agno makes them **`db` + user memories**. You never build the
persistence layer. You pick a backend.

---

# Part II · Common agentic architectures

## Workflows — predefined paths — *deck II · 1/2*

Now, before we pick frameworks — how do people actually *wire* these loops together? Anthropic split
the field cleanly in two, and it's the most useful mental model I know. Put up the workflows plate.

A **workflow** wires LLM calls along **fixed, code-defined paths**. Predictable, testable, cheap.
Five of them recur everywhere:
- **Prompt chaining** — output of one call feeds the next; a deterministic pipeline. (We'll see
  exactly this in ADK: a *researcher → summarizer* chain.)
- **Routing** — classify the input, send it to a specialized handler.
- **Parallelization** — fan out subtasks (or many votes), then gather.
- **Orchestrator–workers** — a lead model breaks the task into subtasks *at runtime* and delegates.
  (That's the Deep Agents *subagent* pattern, later.)
- **Evaluator–optimizer** — one model generates, another critiques and scores, loop until it passes.

The rule on this plate matters: reach for the **simplest** one that solves the task. Don't add agent
autonomy until a fixed path genuinely can't express the problem.

## Agents & multi-agent — model-directed — *deck II · 2/2*

An **agent** is the other half: instead of a fixed path, the **LLM dynamically directs its own
process** in a loop. Put up the agents plate. Four patterns sit on top of the basic loop:
- **ReAct** — the tool-use loop itself; the substrate under every framework here.
- **Reflection** — the agent critiques and revises its own output; best for quality-critical work.
- **Plan-and-execute** — a planner writes a multi-step plan up front; an executor works it. (Deep
  Agents' `write_todos` is exactly this.)
- **Multi-agent (supervisor)** — a supervisor routes to specialists, each with its own tools, prompt,
  and an **isolated context window**.

Anthropic's rule of thumb, and mine: **start with a workflow; add agent autonomy only when the task
needs dynamic decisions at scale.** Keep that in your back pocket as we look at the frameworks.

---

# Part III · Choosing a framework

## The spectrum — control vs. batteries — *deck III*

So which framework? They're not really competitors — they're points on **one axis**. Put up the
spectrum. On the left, **maximum control**: you assemble the loop yourself — that's **LangGraph**.
Then **Google ADK** — code-first, Gemini-native. Then **Agno** — persistence in the constructor.
On the right, **batteries-included**: the whole loop arrives as a production harness — that's
**Deep Agents**. And **Google Agents CLI** sits on top of ADK as scaffolding and deploy tooling, not
a separate runtime. Same spectrum, pick your point.

Here's the framing for the rest of the session: I'll build the **same research assistant** at each
point on this axis, and each one adds **one signature move** — ADK adds *workflow orchestration*,
LangGraph *you-own-the-loop + memory*, Deep Agents *a full research harness*, Agno *durable
cross-session personalization*. Now let's go left to right and *run* each one.

---

# Part IV · Google ADK

*Deck plates IV · 1/3 (building blocks), 2/3 (orchestration), 3/3 (runtime, state & deploy).*

Walk the three ADK plates first: the unit is an **Agent**; tools are just functions; there are three
kinds of agent (LLM agents that think, Workflow agents that orchestrate, Custom agents you subclass);
and a **Runner** drives the loop while **SessionService / Memory / Artifacts** persist everything,
before `adk deploy` ships it to Vertex. **ADK's signature move for us: the same research agent, plus
ADK orchestration** — a `Workflow` that chains a researcher into a summarizer. Now — open the file.
This is `01-google-adk/research_agent/agent.py`.

### The code — `01-google-adk/research_agent/agent.py`

```python
from google.adk import Workflow  # ADK 2.x graph engine (replaces the deprecated SequentialAgent)
from google.adk.agents import LlmAgent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from tavily import TavilyClient
```

Look at what we import, because each one is a concept from the plate:
- **`LlmAgent`** — the reasoning unit. This is "the thinker" — a model plus an instruction plus tools.
- **`Runner`** — the engine. *You don't drive the loop by hand in ADK.* You hand the Runner an agent
  and it runs the whole invocation, streaming events.
- **`InMemorySessionService`** — this is *where the conversation lives.* Swap it for a database or a
  Vertex-managed service and nothing else changes. That's the "swappable services" point from plate 3.
- **`google.genai.types`** — Gemini's content/part types; we wrap the user's text in `types.Content`.
- **`Workflow`** — ADK 2.x's graph-based orchestrator. It *replaced* `SequentialAgent`; you'll see a
  deprecation note if you use the old name. This is the "Workflow agent — the manager" from plate 1.
- **`TavilyClient`** — the live web-search backend. `_tavily = TavilyClient()` reads `TAVILY_API_KEY`.

Now the tool. Watch — there is **no decorator** here:

```python
def web_search(query: str) -> str:
    """Search the web for current information and return the top results.

    Args:
        query: A natural-language search query.

    Returns:
        A synthesized answer followed by the top source snippets.
    """
    ...
    resp = _tavily.search(query, max_results=3, include_answer=True)
    ...
```

That's the foundation plate live. A typed, docstring'd function that really hits the web. When I drop
it into `tools=[...]`, ADK reads the type hint and the docstring and **auto-wraps it as a
`FunctionTool`** — it generates the Gemini function declaration for me. The function *is* the tool; I
wrote zero schema.

The agent itself — and notice it's exported as `root_agent`, off the plate:

```python
root_agent = LlmAgent(
    model="gemini-flash-latest",
    name="research_agent",
    description="A research assistant that answers questions using live web search.",
    instruction=(
        "You are a research assistant. For any question that needs current or "
        "factual information, call the web_search tool, then answer concisely and "
        "cite the sources you used."
    ),
    tools=[web_search],  # native function -> auto-wrapped FunctionTool
)
```

`model` is Gemini. `instruction` is the system prompt — *this* is what tells it "call web_search and
cite". `tools=[web_search]` is where the auto-wrap happens. `name`/`description` matter when this
agent is a *sub-agent* — that's how a parent decides who to delegate to. And it's named
`research_agent` because that's exactly what it is.

Then the orchestration plate, in code — the `Workflow`. This is ADK's one-step-further. Two
`LlmAgent`s, wired in sequence:

```python
researcher = LlmAgent(model=GOOGLE_MODEL, name="researcher", ...,
    instruction="Call web_search for the user's topic and output the raw findings as a bullet list.",
    tools=[web_search])
summarizer = LlmAgent(model=GOOGLE_MODEL, name="summarizer", ...,
    instruction="Read the prior findings in the conversation and write a one-paragraph executive summary.")
research_pipeline = Workflow(
    name="research_pipeline",
    description="Researches a topic, then summarizes it.",
    edges=[("START", researcher, summarizer)],
)
```

That `edges=[("START", researcher, summarizer)]` is a sequential chain — START → researcher →
summarizer (a 3+ element edge tuple wires an unconditional chain). The researcher has the
`web_search` tool and gathers raw findings; the summarizer has **no tools** — it just reads what the
researcher left in the shared conversation and writes the executive summary. That's the "shared
session-state whiteboard" from plate 2, and it's *prompt chaining* from Part II, made concrete.

And finally the runtime plate — how you actually drive it:

```python
runner = Runner(agent=agent, app_name=APP_NAME, session_service=session_service)
content = types.Content(role="user", parts=[types.Part(text=query)])
async for event in runner.run_async(user_id=USER_ID, session_id=SESSION_ID, new_message=content):
    if event.is_final_response() and event.content and event.content.parts:
        final = event.content.parts[0].text.strip()
```

The whole loop — reason, call `web_search`, observe, reason — happens *inside* `run_async`. It
**streams events**: the model's thoughts, the tool call, the tool result. We just watch the stream
and keep the one where `event.is_final_response()` is true.

### Run it — `adk web` (the built-in browser UI)

We're not going to run the script — we're going to use ADK's **own** UI. No UI code from me:

```bash
adk web 01-google-adk --port 8765
```

Open **http://127.0.0.1:8765**, pick `research_agent`, and I'll **type live**: *"What are the most
popular AI agent frameworks in 2026?"* — watch the answer come back **with cited URLs**, then I'll
expand the **Events** panel so you can see the actual `web_search` tool call (the real Tavily query)
and the model's reasoning. Point being: I wrote `agent.py` exposing `root_agent`; `adk web` gave me a
chat interface and a trace view for free. *(Ctrl+C to stop.)*

> For the scaffolded project in `02-google-agents-cli/`: `agents-cli playground` (its native UI), or
> `adk web 02-google-agents-cli/research-agent`. It's the **same research agent** — a `web_search`
> tool on a Gemini `root_agent` — but wrapped in `App(root_agent=..., name="app")` and forced onto an
> AI Studio API key (`GOOGLE_GENAI_USE_VERTEXAI = "False"`). The Agents CLI is the tooling that
> *generated* that whole project — agent, tests, evals, Dockerfile — in one command.

---

# Part V · LangGraph

*Deck plates V · 1/3 (graph = nodes + edges over state), 2/3 (channels, reducers, Pregel super-steps),
3/3 (persistence & deployment).*

Walk the plates: LangGraph is three ideas — a typed **state**, **nodes** that update it, **edges**
that connect them, and the agent loop is just a graph *with a cycle*. Under the hood it's the **Pregel**
super-step model — that's what makes it durable and parallel. And state-in-channels is exactly why it
can checkpoint, resume, and deploy. **LangGraph's signature move: you own the loop, and memory is one
object away.** This file shows the *same* research agent **three ways** — the hand-built loop, the
prebuilt one-liner, and memory — so you can see what the others hide. Open `03-langgraph/agent.py`.

### The code — `03-langgraph/agent.py`

```python
from langchain.agents import create_agent  # prebuilt ReAct agent (replaces langgraph.prebuilt.create_react_agent)
from langchain_core.messages import HumanMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from tavily import TavilyClient
```

Every import is a concept from the plates:
- **`@tool`** (`from langchain_core.tools import tool`) — the decorator that builds the JSON schema
  from the signature + docstring. This is the foundation plate, LangChain's spelling, wrapping the
  same `web_search`.
- **`StateGraph`, `START`, `END`** — the graph **builder** and its two sentinels. You add nodes and
  edges to a `StateGraph`, then `.compile()` it.
- **`add_messages`** — a **reducer**. This is the deep magic on plate 2. More in a second.
- **`ToolNode`** — a prebuilt node that **executes** tool calls. The "Act" step, done for you.
- **`InMemorySaver`** — the **checkpointer**. This is short-term memory from the foundation plate —
  swap it for a SQLite or Postgres saver and the agent persists across restarts, no other change.
- **`create_agent`** — the *current* prebuilt ReAct agent. (Heads up: the older `create_react_agent`
  is deprecated in LangGraph 1.x; `create_agent` is its replacement and the param is `system_prompt`,
  not `prompt`.)

The tool is the same `web_search`, now decorated:

```python
@tool
def web_search(query: str) -> str:
    """Search the web for current information about a query and return the top results."""
    ...

TOOLS = [web_search]
llm = ChatOpenAI(model=OPENAI_MODEL, temperature=0)
```

Now the **state** — this tiny class is the whole "graph = state" idea:

```python
class State(TypedDict):
    messages: Annotated[list, add_messages]
```

`State` is a `TypedDict` shared by every node. The interesting part is `Annotated[list, add_messages]`.
Each key in the state is a **channel**, and the thing in the `Annotated[...]` is its **reducer** — the
rule for how updates merge. `add_messages` means: when a node returns new messages, **append** them
(and de-dupe by id) rather than overwrite. Without a reducer, a write overwrites; with one, it
accumulates. That one annotation is why the conversation grows instead of clobbering itself.

The **nodes** are just functions — state in, partial update out:

```python
def call_model(state: State):
    return {"messages": [_model_with_tools.invoke(state["messages"])]}

def should_continue(state: State):
    return "tools" if getattr(state["messages"][-1], "tool_calls", None) else END
```

`call_model` is the "Reason" step (note `_model_with_tools = llm.bind_tools(TOOLS)` — that's the
schema-attach from the foundation plate). `should_continue` is a **router** — it reads the state and
returns *the name of the next node*: if the model asked for a tool, go to `"tools"`, else `END`.
That's a **conditional edge** from plate 2, and it's literally how the loop and the branching happen.

And here's the loop assembled — and you can see the cycle:

```python
b = StateGraph(State)
b.add_node("call_model", call_model)
b.add_node("tools", ToolNode(TOOLS))
b.add_edge(START, "call_model")
b.add_conditional_edges("call_model", should_continue, {"tools": "tools", END: END})
b.add_edge("tools", "call_model")          # <- the cycle: tools always loops back to the model
return b.compile()
```

*That* is the ReAct loop from plate I·1, fully exposed. START → call_model → (tools → call_model)* →
END. Every other framework today is some version of this graph; LangGraph just lets you see and shape
every edge.

Then the prebuilt path — **view B**, the same loop in one line:

```python
agent = create_agent(model=llm, tools=TOOLS, system_prompt="You are a research assistant. Use web_search for current facts and cite sources.")
```

And **view C** — the signature payoff, **memory with Alice**. Same `create_agent`, plus a
checkpointer and a `thread_id`:

```python
agent = create_agent(model=llm, tools=TOOLS, checkpointer=InMemorySaver())
cfg = {"configurable": {"thread_id": "alice"}}
r1 = agent.invoke({"messages": [{"role": "user", "content": "My name is Alice and I'm researching LangGraph for my team."}]}, cfg)
r2 = agent.invoke({"messages": [{"role": "user", "content": "Based on what I'm researching, what should I read next?"}]}, cfg)
```

Turn 2 *recalls* that Alice is researching LangGraph — because the **`InMemorySaver` checkpointer**
saved the thread's state under `thread_id="alice"`, and turn 2 reuses the same id. That's short-term
memory from the foundation plate, in two lines.

Finally the **module-level `graph`** that lets the UI serve it:

```python
graph = create_agent(model=llm, tools=TOOLS,
    system_prompt="You are a research assistant. For anything needing current or factual "
                  "information, use the web_search tool, then answer concisely and cite the "
                  "source URLs you used.")
```

I export `graph` at module level *on purpose* — that's what `langgraph.json` points at (graph id
`langgraph_agent`) so LangGraph Studio can load it. No checkpointer on *this* one: the dev server and
the LangSmith deployment inject durable, thread-scoped persistence automatically.

### Run it — `langgraph dev` (LangGraph Studio)

```bash
cd 03-langgraph && langgraph dev
```

That opens **LangGraph Studio** in the browser. I'll pick the `langgraph_agent` graph and **type
live**: *"What is the latest stable Python version?"* — and watch the **graph view** light up node by
node: `call_model → tools → call_model`, with the real `web_search` call in the middle. Then the memory
move — and the trick is to send it as **two separate messages in one thread**: first *"My name is Alice
and I'm researching LangGraph for my team."* (Submit, wait), then a **second** message *"What's my name,
and what should I read next?"* — and it recalls Alice + LangGraph, because Studio's **checkpointer** kept
the thread's state. To prove that's memory and not luck, I'll start a **＋ New Thread** and ask again —
it's forgotten. (Heads-up: Studio's **"Memory" tab** shows the long-term **`Store`**, which *this* demo
doesn't use — it's empty here by design; the `Store` is Deep Agents' job, next. Here memory = the thread
checkpointer.) Same `graph` from the file; Studio is the visual debugger, for free. *(Ctrl+C before the
next demo — they share port 2024.)*

**Where this memory lives (LangGraph).** The **checkpointer** saves a *snapshot of the entire graph
state* — every message — after each step, keyed by `thread_id`. In `langgraph dev` that snapshot sits in
the dev server's in-memory runtime (swap it for a SQLite/Postgres saver and it survives restarts; your
code doesn't change). That's *short-term* memory: it's literally the conversation continuing, which is
why you prove it by replying in the **same thread** and disprove it with a **＋ New Thread**. Studio's
**"Memory" tab**, by contrast, is the *long-term* `Store` (cross-thread key/value) — a different
mechanism this demo doesn't touch, so it stays empty. Deep Agents is where the `Store` earns its keep.

---

# Part VI · Deep Agents

*Deck plates VI · 1/4 (what makes an agent "deep" + project structure), 2/4 (the production middleware
stack), 3/4 (backends, storage & memory), 4/4 (the production engineering).*

Walk the plates: a "deep agent" is a normal tool-using agent plus four pillars — a **detailed prompt**,
**planning** (`write_todos`), a **virtual filesystem**, and **subagents**. Plate 2 is the showpiece —
one `create_deep_agent(...)` call assembles a whole **middleware stack** onto a LangGraph graph. Plate
3 is the backends — every file flows through a backend that decides "scratch vs durable memory". Plate
4 is the production internals. **Deep Agents' signature move: the same research assistant, but as a
full deep-research harness** — it plans, delegates to a subagent, writes a real `report.md`, and
remembers Alice across sessions. Open `04-deepagents/agent.py`. This is the climax, so we'll walk it.

### The code — `04-deepagents/agent.py`

First, the imports — notice how few moving parts we *author*:

```python
from deepagents import create_deep_agent
from deepagents.backends import CompositeBackend, FilesystemBackend, StoreBackend
from langgraph.store.memory import InMemoryStore
from tavily import TavilyClient

MODEL = "openai:gpt-4o-mini"
SYSTEM_PROMPT = (HERE / "AGENTS.md").read_text(encoding="utf-8")
```

- **`create_deep_agent`** — this single import is the harness. From plate 2, that one call assembles a
  middleware stack onto a LangGraph graph (we'll read the stack below).
- **`model="openai:gpt-4o-mini"`** — a `provider:model` string. Model-agnostic; this is the only line
  you change to move to Anthropic or Gemini.
- **`SYSTEM_PROMPT` read from `AGENTS.md`** — that's the convention from plate 1. `AGENTS.md` *is* the
  system prompt (it tells the agent to plan, delegate, write `report.md`, and honor memory);
  `deepagents.toml` is the deploy config. Those two files are the required shape.

The tool is — say it with me — the same `web_search`. Now the **subagent**, which is just a dict:

```python
researcher = {
    "name": "researcher",
    "description": "Researches a single subtopic using web_search and returns concise, "
                   "source-cited findings. Delegate one focused subtopic per call.",
    "system_prompt": "You are a focused research assistant. You are given ONE subtopic.\n"
                     "1. Call `web_search` ...\n2. Return 3-6 tight bullet points ...",
    "tools": [web_search],
}
```

This is **multi-agent / orchestrator-workers** from Part II. The main agent hands the `researcher`
**one subtopic at a time** via the built-in `task` tool; the subagent does the `web_search` work *in
its own isolated context window* and returns tight, cited findings. The main agent never sees the
subagent's noisy intermediate context — only its clean result.

Now the **long-term memory** wiring — Deep Agents' headline. A LangGraph `Store` is the durable,
**cross-thread** home for memory (graph state is per-thread; a Store outlives the thread):

```python
memory_store = InMemoryStore()
MEMORY_NAMESPACE = ("research_assistant", "memories")
```

And the **CompositeBackend** — this is the subtle, important bit from plate 3. The *same* `write_file`
tool writes to throwaway scratch **or** durable memory depending only on the **path prefix** you route
it to:

```python
report_backend = FilesystemBackend(root_dir=HERE, virtual_mode=True)
memory_backend = StoreBackend(store=memory_store, namespace=lambda rt: MEMORY_NAMESPACE)
backend = CompositeBackend(
    default=report_backend,                 # everything else -> a REAL file on disk
    routes={"/memories/": memory_backend},  # /memories/... -> durable Store (cross-thread)
)
```

Say this out loud because it's the whole plate-3 idea: `write_file("report.md")` lands a **real
`report.md` on disk** (FilesystemBackend, rooted at this folder, with `virtual_mode=True` blocking
`..`/absolute escapes), while `write_file("/memories/preferences.md")` goes to the **Store** and
survives across conversations and users. One tool, two destinies, decided by the route.

Then **skills** — progressive disclosure:

```python
SKILLS_SOURCES = ["skills/"]
```

A "skill" is a directory with a `SKILL.md` (frontmatter + instructions). deepagents loads it by
**progressive disclosure** — only the name+description sit in the prompt; the agent pulls the full
instructions on demand. We ship `concise-summary`: the house style for the final recap (lead line, ≤5
bullets, one next step).

Optional **Context Hub + versioning** — env-gated, off by default:

```python
if os.getenv("USE_CONTEXT_HUB"):
    from deepagents.backends import ContextHubBackend
    backend = ContextHubBackend("-/deepagents-research")
```

Set `USE_CONTEXT_HUB=1` and files (including `report.md`) persist to a **LangSmith Hub agent repo**
instead of local disk. Every write is a **commit**, so the repo is **commit-hash VERSIONED** — full
history of `report.md`, diff and roll back in LangSmith. We keep it off by default so the live demo
never depends on the network.

Now **assemble the deep agent** — the one call that ties it together:

```python
MEMORY_FILE = "/memories/preferences.md"

agent = create_deep_agent(
    model=MODEL,
    system_prompt=SYSTEM_PROMPT,
    tools=[web_search],
    subagents=[researcher],   # -> SubAgentMiddleware (the `task` tool)
    skills=SKILLS_SOURCES,    # -> SkillsMiddleware (progressive disclosure)
    memory=[MEMORY_FILE],     # -> MemoryMiddleware (always-on memory channel)
    backend=backend,          # -> FilesystemMiddleware (report.md on disk + /memories/ in the Store)
    # NOTE: deliberately NO `store=` here — the deploy platform injects persistence
    # and rejects a graph with a baked-in store. The StoreBackend already holds it.
    # interrupt_on={"write_file": True},  # OPTIONAL human-in-the-loop: pause for approval
)
```

Here's what makes it "deep" — **we wrote a handful of arguments and inherited an entire production
middleware stack.** The file documents the auto-composed order (verified against deepagents 0.6.8
source); read it down:

```
TodoListMiddleware       <- the `write_todos` planning tool
SkillsMiddleware         <- present because we pass skills=
FilesystemMiddleware     <- ls/read/write/edit/glob/grep + our backend
SubAgentMiddleware       <- the `task` tool (present because subagents=)
SummarizationMiddleware  <- auto-summarizes history near the context limit
PatchToolCallsMiddleware <- repairs malformed tool calls
AnthropicPromptCachingMiddleware
MemoryMiddleware         <- present because we pass memory=
HumanInTheLoopMiddleware <- only if interrupt_on=/permissions set
```

**Reading the graph (and why some boxes look "empty").** In Studio's **Graph** tab you'll see these as
nodes — `SkillsMiddleware.before_agent → PatchToolCallsMiddleware.before_agent →
MemoryMiddleware.before_agent → model → TodoListMiddleware.after_model`. A middleware can hook
**`before_agent`** (once, at the start), **`before_model`/`after_model`** (around every LLM call), or
wrap a tool. Several look like they "do nothing" — and that's exactly the point: the harness wires in a
full production stack, and most of it **stays quiet until its trigger fires.** What each one is for:

| Middleware | What it does | When it actually fires |
|---|---|---|
| **TodoListMiddleware** | the `write_todos` tool + reconciles the plan after each model step | every run that plans (you saw the todos) |
| **SkillsMiddleware** | injects skill name+description; loads the full `SKILL.md` on demand (progressive disclosure) | because we pass `skills=` → `concise-summary` |
| **FilesystemMiddleware** | the `ls/read/write/edit/glob/grep` tools, routed through your backend | every file op (`report.md`, `/memories/`) |
| **SubAgentMiddleware** | the `task` tool that spawns the `researcher` subagent | because we pass `subagents=` |
| **MemoryMiddleware** | loads `/memories/preferences.md` into the prompt every run | because we pass `memory=` |
| **SummarizationMiddleware** | compresses old turns when the context gets long | **no-op until** history nears the limit — looks empty in a short demo |
| **PatchToolCallsMiddleware** | repairs malformed tool-call JSON | **no-op unless** the model emits a bad call |
| **AnthropicPromptCachingMiddleware** | inserts prompt-cache breakpoints | **no-op for non-Anthropic models** — silent on gpt-4o-mini |
| **HumanInTheLoopMiddleware** | pauses for human approve/reject before a tool runs | **only if** `interrupt_on=`/permissions set (we didn't) |

So when someone asks *"why is that box empty?"* — that's the honest answer: it's a production safety net
that only activates under its condition (long context, a malformed tool call, an Anthropic model, a
gated action). You inherited every one of them from a single `create_deep_agent(...)` call; otherwise
you'd build and maintain them yourself.

The headline toggle is **`memory=[...]`**, which lights up `MemoryMiddleware`: it loads
`/memories/preferences.md` from the backend **every run** and injects it into the system prompt — the
always-on "what I know about this user" channel. The durable home those memories live in is the
**`StoreBackend`** we wired above (it holds `memory_store`). Note we **don't** pass `store=` to
`create_deep_agent` — the "Where memory lives" box below says why; the short version is the deploy
platform brings its own persistence. The `__main__` block proves it with Alice across **two separate
threads**:

```python
_persist_seed_memory()  # pretend a PRIOR session saved Alice's prefs to /memories/preferences.md

# RUN 1 (thread "session-1"): research frameworks, save report.md, honor Alice's saved prefs
agent.invoke({"messages": [{"role": "user", "content": topic}]}, config={"configurable": {"thread_id": "session-1"}})

# RUN 2 (thread "session-2", a BRAND-NEW conversation): recall Alice from the Store
recall = agent.invoke({"messages": [{"role": "user", "content":
    "Without searching the web, what do you already know about me and my summary preferences? "
    "List my past research topics too."}]}, config={"configurable": {"thread_id": "session-2"}})
```

Run 2 shares **nothing** with run 1 except the `StoreBackend`'s store. It still answers — *Alice, short
≤5-bullet summaries, past topics LangGraph/ADK/Agno* — because that lives in the cross-thread Store, not
the thread. *That* is long-term memory, proven.

### Where the files & memory actually live (and why the "Memory" tab looks empty)

Everyone asks this in Studio, so be explicit — two destinations, one `write_file`:

- **`report.md` → real disk.** The default backend is `FilesystemBackend(root_dir=HERE)`, so the report
  is an actual file at `04-deepagents/report.md`. Open it in your editor — a tangible artifact.
- **`/memories/preferences.md` → the Store, in process memory.** That path routes to `StoreBackend`,
  which keeps it in an `InMemoryStore` — **not** on disk, **not** in Studio's file panel. To *show* it,
  tell the agent in chat: *"read /memories/preferences.md"* and it prints the file via `read_file`.

The gotcha: Studio's **"Memory" tab is empty** for this agent. That tab shows the **platform `Store`**
(the one LangGraph injects). Deep Agents deliberately manages its **own** `StoreBackend`, so its memory
never surfaces there. The proof of memory is the **cross-thread recall** (new thread → "what do you know
about me?") plus the file you can read back — not that tab.

And that is the bridge to deployment: we deliberately give `create_deep_agent` **no** `store=`. The
instant you run `langgraph dev` / deploy to LangSmith, the **platform provides persistence** and
*rejects* a graph carrying its own baked-in store. Because our durable memory lives in the `StoreBackend`
(not on the graph), the agent deploys **unchanged**. Hold that thought — it's exactly what Part VIII
builds on.

### Run it — `langgraph dev` (a deep agent IS a graph)

```bash
cd 04-deepagents && python agent.py     # the scripted climax: plan -> subagent -> report.md -> recall
```

Run the script first — it prints the plan, the final summary, the **real `report.md`** it wrote to
disk, and then RUN 2's cross-session recall of Alice. Then the UI:

```bash
cd 04-deepagents && langgraph dev
```

Studio → the `deep_agent` graph → I'll **type live**: *"Research the current state of AI agent
frameworks — compare LangGraph, Google ADK, and Agno — and save a structured report to report.md."*
Watch the graph view — you'll see it call **`write_todos`** to plan *before* it executes, then the
**subagent** (`task`) fire per subtopic, then **`write_file`** drop the real `report.md`. Say it
plainly: *a deep agent **is** a LangGraph graph — same Studio, but a full production research harness
inside.*

---

# Part VII · Agno

*Deck plates VII · 1/3 (Agent OS in a constructor), 2/3 (teams, workflows & AgentOS), 3/3 (the AgentOS
architecture).*

Walk the plates: Agno's atomic unit is the **Agent**, and its superpower is that **storage, memory,
and knowledge are keyword arguments, not plumbing.** It composes up — Agent → Team → Workflow — and
ships itself as a runtime, **AgentOS**: a FastAPI service with streaming endpoints and a browser
control plane, *running in your cloud, on your database.* **Agno's signature move: the same research
assistant, with durable cross-session personalization that survives a process restart.** Open
`05-agno/agent.py`.

### The code — `05-agno/agent.py`

```python
from tavily import TavilyClient
from agno.agent import Agent
from agno.db.sqlite import SqliteDb
from agno.models.openai import OpenAIChat

agent = Agent(
    name="research-agent",
    model=OpenAIChat(id="gpt-4o-mini"),
    db=SqliteDb(db_file=str(DB_PATH)),   # Storage: session history persisted to SQLite
    tools=[web_search],                  # the same plain function as a tool
    enable_user_memories=True,           # Memory: cross-session user facts (preferences, interests)
    add_history_to_context=True,         # feed prior turns back into context
    instructions=(
        "You are a research assistant. Use the web_search tool whenever a question needs "
        "current, factual, or up-to-date information, and cite the source URLs you used. "
        "Remember the user's stated preferences ... and tailor every future answer to them ..."
    ),
    markdown=True,
)
```

This is the whole agent, and the imports map straight to the three persistence layers on plate 1:
- **`from agno.agent import Agent`** — the atomic unit; the model decides at runtime whether to reason,
  call a tool, or answer.
- **`from agno.models.openai import OpenAIChat`** — and it's **model-agnostic**: swap this one line for
  `from agno.models.google import Gemini` and the whole stack keeps working.
- **`from agno.db.sqlite import SqliteDb`** — the **Storage** layer. `db=SqliteDb(...)` persists the
  session's chat history to a real SQLite file (`tmp/agno.db`). SQLite for dev, Postgres for prod —
  same parameter.
- **`enable_user_memories=True`** — the **Memory** layer. Agno extracts and stores durable facts about
  the user across sessions. (Newer Agno spells this `update_memory_on_run=True`; same idea. And
  `knowledge=...` would be the third layer, RAG — not shown here.)
- **`tools=[web_search]`** — the same `web_search` again; Agno just takes the bare function.

Here's the comparison I want you to feel: in LangGraph, memory was a `checkpointer` object plus a
`thread_id`. Here it's **`db=...` and `enable_user_memories=True` in the constructor.** That's why
Agno wins on time-to-first-running-agent-with-memory — the batteries are keyword arguments, not wiring.

### Run it — the script (Alice across a restart), then the **AgentOS** UI

```bash
cd 05-agno && python agent.py
```

The `__main__` block runs **two turns as Alice** in one session:

```python
uid, sid = "alice", "demo-session"
agent.print_response("Hi, I'm Alice. I'm researching AI agent frameworks and I prefer short, bulleted "
                     "answers. Look up what Agno is and give me the gist.", user_id=uid, session_id=sid)
agent.print_response("What's the latest on the topic I'm researching?", user_id=uid, session_id=sid)
```

Turn 1: Alice states a preference (short bullets) *and* a topic, and the agent **web-searches** Agno.
Turn 2: it remembers the topic and keeps the bulleted format. The kicker — because that all lives in
`SqliteDb`, **re-run the script in a brand-new process** and it *still* knows Alice researches AI
agent frameworks and prefers short bullets. Durable across sessions, surviving a restart — that's the
SQLite file doing the work.

Then the "Agent OS" plate, live — and again, **no UI code from me**. `05-agno/agent_os.py` is tiny:

```python
from agno.os import AgentOS
from agent import agent
agent_os = AgentOS(name="workshop-agent-os", agents=[agent])
app = agent_os.get_app()                       # a FastAPI app
# agent_os.serve(app="agent_os:app", port=7777, reload=False)
```

`AgentOS(agents=[agent])` wraps the agent as a **FastAPI service** — sessions, memory, run history,
audit logs, a control plane:

```bash
python agent_os.py                   # serves AgentOS on http://localhost:7777
```

Then I connect the browser control plane at **os.agno.com** to this local server and chat live. That's
plate 3: the control plane and your app both connect straight to *your* runtime — private by design,
nothing leaves your cloud.

---

# Part VIII · LangSmith

*Deck plates VIII · 1/2 (one pane of glass), 2/2 (the evaluation loop).*

Everything we just built was invisible while it ran. LangSmith is the glass box — and the headline on
plate 1 is that it's **framework-agnostic**: LangChain-family traces natively with a few env vars; ADK
and Agno stream in over OpenTelemetry. So *every* research agent today lands in *one* project. Open
`06-langsmith/trace_demo.py`.

### The code — tracing (`trace_demo.py`)

```python
os.environ.setdefault("LANGSMITH_TRACING", "true")        # the STRING "true"
os.environ.setdefault("LANGSMITH_PROJECT", "agents-workshop")

from langsmith import traceable
from langsmith.wrappers import wrap_openai
```

The whole setup is those two env vars — note `"true"` is the **string**, a classic gotcha. Then three
ways in:
- the LangGraph research `agent` traces **automatically** — no code change, that's the env vars doing
  the work;
- **`@traceable`** turns *any* plain function into a span in the trace tree;
- **`wrap_openai`** traces a raw OpenAI client — for code that isn't LangChain at all.

So whatever your code, it can land in the waterfall. Run it:

```bash
python 06-langsmith/trace_demo.py
```

Then **open smith.langchain.com → project `agents-workshop`** and show the **waterfall**: every node,
its latency, token counts, the exact input/output — including the `web_search` call and what it
returned. *This* is what you stare at when an agent misbehaves.

### The code — evaluation (`evaluate_demo.py`) — *deck VIII · 2/2*

This is the centerpiece. Walk the eval-loop plate: a **dataset** of examples → your **target** runs on
each → **evaluators** score them → an **experiment** you compare. We evaluate the **research agent**
against a dataset named `research-agent-evals`. In code:

```python
ls_client.create_examples(dataset_id=ds.id, examples=[
    {"inputs": {"question": "..."}, "outputs": {"answer": "..."}}, ...
])

def keyword_match(inputs: dict, outputs: dict, reference_outputs: dict) -> dict:   # heuristic
    return {"key": "keyword_match", "score": 1 if ... else 0}

def llm_judge(inputs: dict, outputs: dict, reference_outputs: dict) -> dict:       # LLM-as-judge
    ...

results = ls_client.evaluate(target, data=DATASET_NAME,
                             evaluators=[keyword_match, llm_judge], experiment_prefix="workshop-run")
```

Two things to point at: the evaluator signature is the **current** form — `(inputs, outputs,
reference_outputs)` — and `create_examples` takes `examples=[{"inputs":…, "outputs":…}]`. One evaluator
is a cheap heuristic; the other is a model grading the answer 0/1. `evaluate(...)` runs the research
agent over every example and scores each — that's an **experiment**.

```bash
python 06-langsmith/evaluate_demo.py
```

Open the **compare** view: every row is an example, every column an evaluator score. Change a prompt,
re-run, and LangSmith diffs the experiments. *This is how you stop saying "it feels better" and start
measuring it.* And `feedback_monitoring.py` rounds it out — `config={"tags":[...], "metadata":{...}}`
on an invoke, `client.list_runs(filter='has(tags,"workshop")')`, `client.create_feedback(...)`, and
`with tracing_context(enabled=False):` to skip tracing for test runs.

### Deploy — putting ADK, LangGraph & Deep Agents *on* LangSmith

The plate says: LangGraph and Deep Agents deploy **into** LangSmith; ADK deploys to Vertex. But we can
put **all three** research agents on LangSmith. LangGraph and Deep Agents are already LangGraph graphs
— the same `langgraph dev` server we ran *is* a local Agent Server, and one command ships it:

```bash
cd 03-langgraph            && langgraph deploy --name lg-demo
cd 04-deepagents           && langgraph deploy --name deepagent-demo
```

ADK is the interesting one — it has no native LangSmith deploy, so we **wrap it as a graph**. Open
`deploy/adk-on-langsmith/agent.py`:

```python
from google.adk.runners import Runner
from saf_sdk.adk import LangsmithSessionService, wrap

research_agent = LlmAgent(model="gemini-flash-latest", name="research_agent",
    instruction="You are a research assistant. ... call the web_search tool ... cite the sources ...",
    tools=[web_search])

agent = wrap(
    Runner(
        agent=research_agent,
        app_name="adk_research_agent",
        session_service=LangsmithSessionService(),
    )
)
```

That `wrap(Runner(...))` from **`saf_sdk.adk`** turns an ADK Runner into a LangGraph-compatible graph
(served under graph id `adk_research_agent`), and `LangsmithSessionService()` persists the ADK session
state through LangSmith. So now the *same* `langgraph dev` / `langgraph deploy` commands work on an ADK
agent:

```bash
cd deploy/adk-on-langsmith && langgraph dev        # local Studio, interactive
cd deploy/adk-on-langsmith && langgraph deploy --name adk-demo
```

Open **LangSmith → Deployments**, chat the hosted agent, and every run — ADK, LangGraph, Deep Agents —
lands in the **same** `agents-workshop` project. One pane of glass, exactly like plate 1 promised.

---

# Part IX · Why Deep Agents is production-grade

*Deck plates IX · 1/2 (Deep Agents vs. the field), 2/2 (why it's production-grade).*

Let's land the plane. Put up the comparison matrix. All five frameworks built the same research
assistant — the question is how much production harness you get *for free*. Read the green column
down: planning, virtual filesystem, subagents, auto-summarization, durable human-in-the-loop,
sandboxed execution, long-term memory — all **built-in** for Deep Agents, where the others say "DIY"
or "partial". It's model-agnostic like LangGraph and Agno, and it deploys to LangSmith.

Then the last plate — and this is the honest pitch. "Production-grade" isn't a slogan, it's a
checklist: planning, a filesystem to offload context, subagents with isolated context, auto-summarize,
tool-call repair, durable HITL, a sandbox, permissions, per-model tuning, prompt caching, O(N²)→O(N)
checkpoints, multi-tenancy and observability. Every one of those is real engineering you'd otherwise
build and maintain — and **all of it is one `create_deep_agent(...)` call**, because it's a LangGraph
graph underneath, so it inherits durability, streaming, and a one-command managed deployment.

So the one sentence to walk out with: **LangGraph when you want to own the loop; Deep Agents when you
want the loop to already *be* a production harness** — and whichever you pick, you observe and
evaluate it in LangSmith. Same research assistant, five times; the difference was always the harness.

---

## The run-command cheat sheet

| # | Segment | Command | UI |
|---|---------|---------|----|
| 1 | Google ADK | `adk web 01-google-adk --port 8765` | http://127.0.0.1:8765 |
| 1b | Agents CLI | `agents-cli playground` *(in `02-google-agents-cli/research-agent`)* | local playground |
| 2 | LangGraph | `cd 03-langgraph && langgraph dev` | LangGraph Studio |
| 3 | Deep Agents | `cd 04-deepagents && python agent.py` then `langgraph dev` | terminal + Studio |
| 4 | ADK → LangSmith | `cd deploy/adk-on-langsmith && langgraph dev` *(+ `langgraph deploy`)* | Studio + LangSmith |
| 5 | LangSmith trace | `python 06-langsmith/trace_demo.py` → smith.langchain.com | LangSmith web |
| 5 | LangSmith eval | `python 06-langsmith/evaluate_demo.py` | LangSmith web |
| 5 | Real deploy | `langgraph deploy --name …` *(in 03 / 04 / deploy/adk-on-langsmith)* | LangSmith → Deployments |
| ★ | Agno | `cd 05-agno && python agent.py` then `python agent_os.py` | os.agno.com |

> **One `langgraph dev` at a time** — they all bind port 2024; `Ctrl+C` before the next.
> Every demo needs **`TAVILY_API_KEY`** (the live web search) plus its model key.
> The deck is `diagrams/index-redesign.html` (open it fullscreen). The scripted
> `python <folder>/agent.py` runs work as non-interactive fallbacks / pre-flight warmers.
> Graph ids registered by `langgraph dev`: `langgraph_agent` (03), `deep_agent` (04),
> `adk_research_agent` (deploy/adk-on-langsmith).
