"""LangSmith — datasets + evaluation for the research assistant (Workshop Segment 6B).

The shared workshop use case: a research assistant powered by live web search (Tavily).
Create a dataset of research questions, define a heuristic evaluator + an LLM-as-judge,
and run evaluate() so the agent's answers are scored against web-findable references.
Evaluator signature is the CURRENT form: (inputs, outputs, reference_outputs).

Run:
    python evaluate_demo.py    # needs OPENAI_API_KEY + LANGSMITH_API_KEY + TAVILY_API_KEY
"""

from __future__ import annotations

import os

from dotenv import load_dotenv

load_dotenv()
os.environ.setdefault("LANGSMITH_PROJECT", "agents-workshop")

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langchain.agents import create_agent
from langsmith import Client
from tavily import TavilyClient

_tavily = TavilyClient()  # reads TAVILY_API_KEY from the environment


@tool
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


agent = create_agent(
    model=ChatOpenAI(model="gpt-4o-mini", temperature=0),
    tools=[web_search],
    system_prompt=(
        "You are a research assistant. Use the web_search tool to find current, "
        "factual information, then answer concisely and cite your sources."
    ),
)
ls_client = Client()
DATASET_NAME = "research-agent-evals"


def build_dataset():
    """Recreate the dataset cleanly so this is re-runnable."""
    try:
        ls_client.delete_dataset(dataset_id=ls_client.read_dataset(dataset_name=DATASET_NAME).id)
    except Exception:
        pass
    ds = ls_client.create_dataset(dataset_name=DATASET_NAME)
    ls_client.create_examples(dataset_id=ds.id, examples=[
        {"inputs": {"question": "What company created the Claude family of AI models?"}, "outputs": {"answer": "Anthropic"}},
        {"inputs": {"question": "Who created the Python programming language?"}, "outputs": {"answer": "Guido"}},
        {"inputs": {"question": "What does the acronym GPU stand for?"}, "outputs": {"answer": "graphics"}},
        {"inputs": {"question": "What company develops the LangGraph framework?"}, "outputs": {"answer": "LangChain"}},
    ])
    return ds


def target(inputs: dict) -> dict:
    """The application under test."""
    out = agent.invoke({"messages": [{"role": "user", "content": inputs["question"]}]})
    return {"output": out["messages"][-1].content}


def keyword_match(inputs: dict, outputs: dict, reference_outputs: dict) -> dict:
    """Heuristic: did the expected keyword appear in the output?"""
    expected = reference_outputs.get("answer", "").lower()
    produced = outputs.get("output", "").lower()
    return {"key": "keyword_match", "score": 1 if expected in produced else 0}


_judge = ChatOpenAI(model="gpt-4o-mini", temperature=0)


def llm_judge(inputs: dict, outputs: dict, reference_outputs: dict) -> dict:
    """LLM-as-judge: gpt-4o-mini scores correctness 0/1."""
    prompt = (
        f"Question: {inputs.get('question')}\n"
        f"Reference (keyword): {reference_outputs.get('answer')}\n"
        f"Model answer: {outputs.get('output')}\n\n"
        "Reply with ONLY a single number: 1 if correct/on-topic, else 0."
    )
    verdict = _judge.invoke(
        [SystemMessage("You are a strict grader. Output only 0 or 1."), HumanMessage(prompt)]
    ).content.strip()
    return {"key": "llm_judge_correctness", "score": 1 if verdict.startswith("1") else 0}


if __name__ == "__main__":
    build_dataset()
    results = ls_client.evaluate(
        target,
        data=DATASET_NAME,
        evaluators=[keyword_match, llm_judge],
        max_concurrency=2,
        experiment_prefix="research-agent-run",
    )
    print(results)
    print("\nOpen the dataset in LangSmith to compare experiment runs side by side.")
