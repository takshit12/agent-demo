# 04 · Deep Agents — teaching script

**Folder:** `04-deepagents/` · **Run:** `python 04-deepagents/agent.py` · **Needs:** `OPENAI_API_KEY`

▶ **Say (open):** "In LangGraph we *built* the loop. Deep Agents is the loop already assembled as
a **production harness**. One constructor call gives you planning, a virtual file system,
subagents, auto-summarization, human-in-the-loop, prompt caching, and per-model tuning. We bring
a tool and a prompt; it brings the other 90%."

---

## The code, walked

### The tool — a safe, mock `send_email`
```python
@tool
def send_email(recipient: str, subject: str, body: str) -> bool:
    """Send an email to a recipient. (MOCK — prints instead of really sending.)"""
    print(...the email...)
    return True
```
- Same `@tool` pattern as everywhere. A mock so nothing actually sends.

### The whole agent — one call
```python
SYSTEM_PROMPT = Path(__file__).with_name("AGENTS.md").read_text()

agent = create_deep_agent(
    model="openai:gpt-4o-mini",
    system_prompt=SYSTEM_PROMPT,
    tools=[send_email],
    # interrupt_on={"send_email": True},   # production: pause for human approval before sending
)
```
Walk it:
- `model="openai:gpt-4o-mini"` — a provider:model string; Deep Agents resolves it.
- `system_prompt` is read from **`AGENTS.md`** — the convention for an agent's identity.
- `tools=[send_email]` — our one tool. **But the agent gets far more than that.**

▶ **Say (the key point):** "That single call assembled — verified from the source — a stack of
middleware: `write_todos` planning, a filesystem (`ls`/`read_file`/`write_file`/`edit_file`/`glob`/
`grep`), a `task` tool for **subagents** with isolated context, **auto-summarization** when the
history grows, tool-call **repair**, **prompt caching**, and a hook for **human-in-the-loop**.
I added one tool; I inherited a production agent."

### The convention layout (show the folder)
```
04-deepagents/
├── agent.py          # the create_deep_agent(...) call
├── AGENTS.md         # system prompt / identity
├── deepagents.toml   # deploy config:  [agent] name + model
└── skills/concise-email/SKILL.md
```
▶ **Say:** "This shape — `AGENTS.md` + `deepagents.toml` + `skills/` — is exactly what the
managed deployment versions in LangSmith. The thing you run locally is the thing that ships."

### Production details worth naming (from the source)
- The `execute` shell tool only runs under a **sandbox backend** — no accidental shell on your laptop.
- Filesystem + subagent middleware are **non-removable** (a security guarantee around permissions).
- Message state uses a **delta channel** that keeps checkpoint growth **linear, not quadratic**, so
  long runs don't explode.
- Every run is auto-tagged `ls_integration: deepagents`, so it **identifies itself in LangSmith**.

---

## Run it
```bash
python 04-deepagents/agent.py
```

## What you'll see (verified)
```
--- send_email (mock) ---
To: team@example.com
Subject: Summary of Friday's Production Deploy

Dear Team, ...summary of Friday's deploy... Best, [Your Name]
-------------------------

I've sent the note summarizing Friday's production deploy to the team...
```
▶ **Say after:** "Watch the order: it understood the multi-step request, drafted the email, then
called `send_email`. For bigger tasks it calls `write_todos` first and works the plan — and
you'll *see* that plan as steps when we open this run in LangSmith next segment."

---

## Test / exercise
- **Uncomment `interrupt_on={"send_email": True}`** and re-run: the agent now **pauses** before
  sending, waiting for human approval. That's production human-in-the-loop in one line.
- Change `AGENTS.md` to give the agent a different persona; re-run and watch the tone change.
- Add a second tool (e.g. `lookup_oncall(team)`), ask it to "email whoever is on call," and watch
  it chain both tools.

▶ **Say (transition):** "Most complete harness — that's Deep Agents. Now the *fastest to stand
up*, with persistence in the constructor — Agno."
