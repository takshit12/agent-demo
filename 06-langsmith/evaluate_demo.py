"""LangSmith — datasets + evaluation (Workshop Segment 6B).

Create a dataset, define a heuristic evaluator + an LLM-as-judge, and run evaluate().
Evaluator signature is the CURRENT form: (inputs, outputs, reference_outputs).

Run:
    python evaluate_demo.py    # needs OPENAI_API_KEY + LANGSMITH_API_KEY
"""

from __future__ import annotations

import os

from dotenv import load_dotenv

load_dotenv()
os.environ.setdefault("LANGSMITH_PROJECT", "agents-workshop")

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from langsmith import Client


@tool
def get_weather(city: str) -> str:
    """Get the current weather for a given city (mock)."""
    return f"{city}: 28C, light clouds"


agent = create_react_agent(model=ChatOpenAI(model="gpt-4o-mini", temperature=0), tools=[get_weather])
ls_client = Client()
DATASET_NAME = "agent-workshop-evals"


def build_dataset():
    """Recreate the dataset cleanly so this is re-runnable."""
    try:
        ls_client.delete_dataset(dataset_id=ls_client.read_dataset(dataset_name=DATASET_NAME).id)
    except Exception:
        pass
    ds = ls_client.create_dataset(dataset_name=DATASET_NAME)
    ls_client.create_examples(dataset_id=ds.id, examples=[
        {"inputs": {"question": "What is 12 * 12?"}, "outputs": {"answer": "144"}},
        {"inputs": {"question": "What's the weather in Bengaluru?"}, "outputs": {"answer": "clouds"}},
        {"inputs": {"question": "What is 2 ** 10?"}, "outputs": {"answer": "1024"}},
        {"inputs": {"question": "Draft an email subject line about a Friday deploy."}, "outputs": {"answer": "deploy"}},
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
        experiment_prefix="workshop-run",
    )
    print(results)
    print("\nOpen the dataset in LangSmith to compare experiment runs side by side.")
