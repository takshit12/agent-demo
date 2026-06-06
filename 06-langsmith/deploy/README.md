# Deploying agents

Two paths to take a local agent to a managed server.

## 1. LangGraph Platform
Wrap your graph with a `langgraph.json` and ship it:
```bash
pip install -U "langgraph-cli[inmem]"
langgraph dev            # local Studio (browser UI for chat + graph inspection)
langgraph deploy         # managed deployment on LangSmith
```
You get a persistent API with threads, streaming, auth, and a checkpointer/store — without
building the server yourself. Google ADK agents can ship this way too: the
[`adk-deployment-demo`](https://github.com/langchain-samples/adk-deployment-demo) wraps a `Runner`
with a LangSmith session service and runs `langgraph deploy`.

## 2. Fleet → export to code
`fleet_export_template/` is a reference copy of the LangSmith **Fleet** "export to code" starter:
1. Build an agent visually in the Fleet UI.
2. Export it as a `.zip`; unzip into `fleet_export_template/fleet/`.
3. `make setup`, then `make dev` (Studio) or `make run` (terminal REPL).

`fleet-deepagents-export` is a real PyPI package (`0.0.1`); the template depends on it. See
[`../../references/05-fleet-export-to-code.md`](../../references/05-fleet-export-to-code.md) for the
verified, verbatim details.
