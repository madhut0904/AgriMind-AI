import logging
import time
from typing import TypedDict
from langgraph.graph import END, StateGraph
from app.agents.crop_analysis_agent import analyze_image
from app.agents.agricultural_advisory_agent import create_advisory
from app.agents.farm_planning_agent import create_plan
from app.schemas import AdvisoryFinding, ImageFinding, PlanFinding

logger = logging.getLogger(__name__)


class WorkflowState(TypedDict, total=False):
    image: bytes
    mime: str
    crop_name: str
    growth_stage: str
    location: str | None
    notes: str | None
    finding: ImageFinding
    advisory: AdvisoryFinding
    plan: PlanFinding
    logs: list[dict]
    error: str | None


async def _run_agent(name: str, state: WorkflowState, run):
    start = time.monotonic()
    try:
        output = await run()
        log = {"agent_name": name, "execution_status": "completed", "execution_time": round(time.monotonic() - start, 3), "error_message": None}
        return {**output, "logs": [*state.get("logs", []), log]}
    except Exception as exc:
        logger.exception("%s failed", name)
        log = {"agent_name": name, "execution_status": "failed", "execution_time": round(time.monotonic() - start, 3), "error_message": str(exc)[:500]}
        return {"error": f"{name} failed", "logs": [*state.get("logs", []), log]}


async def image_node(state: WorkflowState):
    return await _run_agent("crop_image_analysis", state, lambda: _image(state))


async def _image(state):
    return {"finding": await analyze_image(state["image"], state["mime"], state["crop_name"], state["growth_stage"], state.get("notes"))}


async def advisory_node(state: WorkflowState):
    return await _run_agent("agricultural_advisory", state, lambda: _advisory(state))


async def _advisory(state):
    return {"advisory": await create_advisory(state["finding"], state["crop_name"], state["growth_stage"], state.get("location"))}


async def plan_node(state: WorkflowState):
    return await _run_agent("farm_planning", state, lambda: _plan(state))


async def _plan(state):
    return {"plan": await create_plan(state["finding"], state["advisory"], state["crop_name"], state["growth_stage"], state.get("location"))}


def validate_node(state: WorkflowState):
    if not all((state.get("finding"), state.get("advisory"), state.get("plan"))):
        return {"error": "Incomplete agent result"}
    return {}


def next_step(state: WorkflowState):
    return "stop" if state.get("error") else "continue"


builder = StateGraph(WorkflowState)
builder.add_node("image", image_node)
builder.add_node("advisory", advisory_node)
builder.add_node("plan", plan_node)
builder.add_node("validate", validate_node)
builder.set_entry_point("image")
builder.add_conditional_edges("image", next_step, {"stop": END, "continue": "advisory"})
builder.add_conditional_edges("advisory", next_step, {"stop": END, "continue": "plan"})
builder.add_conditional_edges("plan", next_step, {"stop": END, "continue": "validate"})
builder.add_edge("validate", END)
workflow = builder.compile()

