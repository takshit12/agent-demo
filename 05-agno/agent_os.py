"""Agno — serve the agent through its built-in AgentOS web UI (no custom UI).

AgentOS wraps the agent as a FastAPI service (sessions, memory, a control plane). Connect a
browser UI at https://os.agno.com pointed at this local server.

Run:
    python agent_os.py        # serves on http://localhost:7777  (needs OPENAI_API_KEY)
"""

from __future__ import annotations

from agno.os import AgentOS

from agent import agent  # the Agno agent from agent.py (model + tool + SqliteDb + user memory)

agent_os = AgentOS(name="workshop-agent-os", agents=[agent])
app = agent_os.get_app()  # a FastAPI app


if __name__ == "__main__":
    # Serves the AgentOS API + UI; open https://os.agno.com and connect to this local URL.
    agent_os.serve(app="agent_os:app", port=7777, reload=False)
