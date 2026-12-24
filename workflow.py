import json
import os
from typing import Literal, TypedDict

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt
from pydantic import BaseModel, Field


MAX_ATTEMPTS = 3


class GameSpec(BaseModel):
    title: str = Field(description="A short title for the game")
    objective: str = Field(description="What the player is trying to achieve")
    rules: list[str] = Field(description="Complete gameplay rules")
    controls: list[str] = Field(description="Mouse or keyboard controls")
    ui_elements: list[str] = Field(description="What must be visible on screen")
    win_condition: str = Field(description="How the game is won")
    draw_condition: str = Field(description="How the game ends without a winner")
    restart_behavior: str = Field(description="How the player starts a new round")


class ReviewVerdict(BaseModel):
    accepted: bool = Field(description="True only when the code satisfies every requirement")
    feedback: list[str] = Field(description="Specific fixes required before acceptance")


class WorkflowState(TypedDict):
    game_request: str
    preferences: str
    spec: dict[str, object]
    design_feedback: str
    human_approved: bool
    code: str
    base_code: str
    accepted: bool
    feedback: list[str]
    attempt: int
    review_history: list[dict[str, object]]

load_dotenv(override=True)

MODEL_ID = "gemini-3.5-flash-lite"

api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    raise ValueError("GOOGLE_API_KEY is missing from .env")

llm = ChatGoogleGenerativeAI(
    model=MODEL_ID,
    google_api_key=api_key,
    temperature=0.2,
    max_retries=2,
)
designer_llm = llm.with_structured_output(
    schema=GameSpec.model_json_schema(), method="json_schema"
)
reviewer_llm = llm.with_structured_output(
    schema=ReviewVerdict.model_json_schema(), method="json_schema"
)


def extract_python(text: str) -> str:
    # Remove Markdown fences before saving generated source.
    cleaned = text.strip()
    if cleaned.startswith("```"):
        lines = cleaned.splitlines()[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        cleaned = "\n".join(lines)
    return cleaned.strip()


def design_game(state: WorkflowState) -> dict[str, object]:
    # Include human feedback only after a rejected plan.
    revision = ""
    if state["design_feedback"]:
        revision = (
            f"\nPrevious plan:\n{json.dumps(state['spec'], indent=2)}"
            f"\nRevise it with this feedback: {state['design_feedback']}"
            "\nThe feedback overrides the original preferences where they conflict."
        )
    if state.get("base_code") and not revision:
        revision = (
            f"\nThis revises an existing game. Its specification:\n{json.dumps(state['spec'], indent=2)}"
            "\nKeep everything the same except what the last revision request asks for."
        )
    spec = designer_llm.invoke(
        f"""
You are the Designer in a small game studio.
Create a complete specification from the request and preferences below.
Preserve every preference and include rules, controls, endings, and restart behavior.

Casual request: {state['game_request']}
Player preferences: {state['preferences']}
{revision}
""".strip()
    )
    return {"spec": spec}


def human_approval(state: WorkflowState) -> Command[Literal["design", "develop"]]:
    # Pause before any source code is generated.
    decision = interrupt({"question": "Approve this game plan?", "spec": state["spec"]})
    if decision["approved"]:
        return Command(update={"human_approved": True}, goto="develop")
    return Command(
        update={"design_feedback": decision["feedback"], "human_approved": False},
        goto="design",
    )


def develop_game(state: WorkflowState) -> dict[str, object]:
    # Add Reviewer feedback to later Developer attempts.
    repair_context = ""
    if state["feedback"]:
        repair_context = (
            "\nThe previous draft was rejected. Apply every item below:\n- "
            + "\n- ".join(state["feedback"])
        )
    # Edit the latest draft, or the saved version being revised.
    current = state["code"] or state.get("base_code", "")
    if current:
        repair_context += (
            "\n\nCurrent source. Edit this code instead of writing a new game."
            "\nKeep its structure, names, colors, layout and behavior."
            "\nChange only what the specification or fixes require, and return the whole file:\n"
            + current
        )
    response = llm.invoke(
        f"""
You are the Developer. Write the complete source for the approved specification.

Specification:
{json.dumps(state['spec'], indent=2)}
{repair_context}

Requirements:
- Return only Python source code, with no Markdown fences or explanation.
- Use only the Python standard library and pygame-ce through `import pygame`.
- Produce one self-contained file with no external assets.
- Make it compatible with Pygbag in a browser.
- Define `async def main()` and yield with `await asyncio.sleep(0)` once per frame.
- End with `asyncio.run(main())`.
- Implement every approved rule, control, ending, and restart behavior.
""".strip()
    )
    return {"code": extract_python(response.text), "attempt": state["attempt"] + 1}


def review_game(state: WorkflowState) -> dict[str, object]:
    # Keep each candidate beside its decision and fixes.
    original = ""
    if state.get("base_code"):
        original = (
            f"\n\nRequest history (the last revision is the new change): {state['game_request']}"
            "\nReject the candidate if it rewrites or changes things the revision did not ask for."
            f"\nOriginal source:\n{state['base_code']}"
        )
    verdict = reviewer_llm.invoke(
        f"""
You are the Reviewer. Compare the candidate source with the specification.
Accept only if it is complete, playable, uses pygame-ce and the standard library,
follows Pygbag's asynchronous-loop pattern, and implements every requirement.
Return concise, actionable defects when rejecting the candidate.

Specification:
{json.dumps(state['spec'], indent=2)}

Candidate source:
{state['code']}
{original}
""".strip()
    )
    accepted = bool(verdict["accepted"])
    feedback = list(verdict["feedback"])
    history = state["review_history"] + [
        {
            "attempt": state["attempt"],
            "code": state["code"],
            "accepted": accepted,
            "feedback": feedback,
        }
    ]
    return {"accepted": accepted, "feedback": feedback, "review_history": history}


def route_after_review(state: WorkflowState) -> Literal["revise", "finish"]:
    # Stop on acceptance or after three candidates.
    if state["accepted"] or state["attempt"] >= MAX_ATTEMPTS:
        return "finish"
    return "revise"


def build_workflow():
    # Require human approval before entering the automated repair loop.
    builder = StateGraph(WorkflowState)
    builder.add_node("design", design_game)
    builder.add_node("approval", human_approval)
    builder.add_node("develop", develop_game)
    builder.add_node("review", review_game)
    builder.add_edge(START, "design")
    builder.add_edge("design", "approval")
    builder.add_edge("develop", "review")
    builder.add_conditional_edges(
        "review", route_after_review, {"revise": "develop", "finish": END}
    )
    return builder.compile(checkpointer=InMemorySaver())


graph = build_workflow()


def run_workflow(
    thread_id: str,
    game_request: str = "",
    preferences: str = "",
    decision: dict[str, object] | None = None,
) -> WorkflowState:
    # Start or resume one checkpointed graph thread.
    config = {"configurable": {"thread_id": thread_id}}
    if decision is not None:
        return graph.invoke(Command(resume=decision), config=config)
    return graph.invoke(
        {
            "game_request": game_request.strip(),
            "preferences": preferences.strip(),
            "spec": {},
            "design_feedback": "",
            "human_approved": False,
            "code": "",
            "base_code": "",
            "accepted": False,
            "feedback": [],
            "attempt": 0,
            "review_history": [],
        },
        config=config,
    )