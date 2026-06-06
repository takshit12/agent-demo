"""Deep Agents — email drafting agent (Workshop Segment 4).

Adapted from the official, MIT-licensed langchain-samples email_agent:
https://github.com/langchain-samples/deepagents-with-langsmith/blob/main/agents/email_agent/agent.py

This local version is SAFE and credential-free: `send_email` is a MOCK that prints the
message instead of sending it, so the agent runs end-to-end with only OPENAI_API_KEY.
The production pattern (a real Gmail send gated behind human approval via `interrupt_on`)
is shown in comments below and in the upstream file.

Run:
    python agent.py
Deploy (reads deepagents.toml + AGENTS.md):
    uv tool install deepagents-cli && deepagents deploy
"""

from __future__ import annotations

from pathlib import Path

from deepagents import create_deep_agent
from langchain_core.tools import tool

MODEL = "openai:gpt-4o-mini"
SYSTEM_PROMPT = Path(__file__).with_name("AGENTS.md").read_text(encoding="utf-8")


@tool
def send_email(recipient: str, subject: str, body: str) -> bool:
    """Send an email to a recipient. (MOCK — prints instead of really sending.)

    Args:
        recipient: Email address or name of the recipient.
        subject: The final subject line.
        body: The final email body.

    Returns:
        True once the email has been "sent".
    """
    print(
        f"\n--- send_email (mock) ---\n"
        f"To: {recipient}\nSubject: {subject}\n\n{body}\n"
        f"-------------------------\n"
    )
    return True


agent = create_deep_agent(
    model=MODEL,
    system_prompt=SYSTEM_PROMPT,
    tools=[send_email],
    # PRODUCTION: gate the real send behind a human approve/reject. With this set, the
    # runtime interrupts BEFORE send_email runs and waits for approval:
    #     interrupt_on={"send_email": True},
)


if __name__ == "__main__":
    result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": "Draft and send a short note to the team summarizing Friday's production deploy.",
                }
            ]
        }
    )
    print(result["messages"][-1].content)
