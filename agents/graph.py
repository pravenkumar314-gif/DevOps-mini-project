"""
3PigeonAI Agent Graph

Workflow:

User Question
      ↓
Planner
      ↓
Execution Plan
      ↓
Specialized Agents
      ↓
Agent Results
      ↓
Synthesizer
      ↓
Final Answer
"""

import time

from langgraph.graph import StateGraph, END

from agents.state import AgentState

from agents.planner_agent import PlannerAgent
from agents.resume_agent import ResumeAgent
from agents.jd_agent import JDAgent
from agents.ats_agent import ATSAgent
from agents.skill_gap_agent import SkillGapAgent
from agents.rewrite_agent import RewriteAgent
from agents.interview_agent import InterviewAgent
from agents.synthesizer_agent import SynthesizerAgent

from backend.utils.logger import logger


# =========================================================
# Agent Instances
# =========================================================

logger.info("=" * 60)
logger.info("CREATING PHASE 3 AGENTS")
logger.info("=" * 60)

planner = PlannerAgent()
resume_agent = ResumeAgent()
jd_agent = JDAgent()
ats_agent = ATSAgent()
skill_gap_agent = SkillGapAgent()
rewrite_agent = RewriteAgent()
interview_agent = InterviewAgent()
synthesizer_agent = SynthesizerAgent()

logger.info("=" * 60)
logger.info("ALL PHASE 3 AGENTS CREATED")
logger.info("=" * 60)


# =========================================================
# Planner
# =========================================================

def run_planner(state: AgentState) -> AgentState:

    start = time.perf_counter()

    logger.info("=" * 60)
    logger.info("PHASE 3 WORKFLOW STARTED")
    logger.info("Question: %s", state.get("question"))
    logger.info("Running Planner Agent")

    result = planner.run(state)

    elapsed = time.perf_counter() - start

    logger.info(
        "Planner completed in %.2f seconds",
        elapsed
    )

    logger.info(
        "Execution Plan: %s",
        result.get("execution_plan", [])
    )

    logger.info("=" * 60)

    return result


# =========================================================
# Execute Current Agent
# =========================================================

def run_current_agent(
    state: AgentState
) -> AgentState:

    start = time.perf_counter()

    plan = state.get(
        "execution_plan",
        []
    )

    index = state.get(
        "current_agent_index",
        0
    )

    if index >= len(plan):

        logger.info(
            "No remaining agents to execute."
        )

        return state

    agent_name = plan[index]

    logger.info("=" * 60)
    logger.info(
        "AGENT %d/%d STARTED: %s",
        index + 1,
        len(plan),
        agent_name
    )

    try:

        # --------------------------------------------------
        # Select Agent
        # --------------------------------------------------

        if agent_name == "resume":

            result = resume_agent.run(state)

        elif agent_name == "jd":

            result = jd_agent.run(state)

        elif agent_name == "ats":

            result = ats_agent.run(state)

        elif agent_name == "skill_gap":

            result = skill_gap_agent.run(state)

        elif agent_name == "rewrite":

            result = rewrite_agent.run(state)

        elif agent_name == "interview":

            result = interview_agent.run(state)

        else:

            raise ValueError(
                f"Unknown agent: {agent_name}"
            )

        # --------------------------------------------------
        # Store Result
        # --------------------------------------------------

        agent_results = state.get(
            "agent_results",
            []
        )

        agent_results.append({

            "agent": agent_name,

            "answer": result.get(
                "final_answer",
                ""
            ),

            "sources": result.get(
                "sources",
                []
            )

        })

        state["agent_results"] = agent_results

        # --------------------------------------------------
        # Merge Sources
        # --------------------------------------------------

        state["sources"] = _merge_sources(

            state.get(
                "sources",
                []
            ),

            result.get(
                "sources",
                []
            )

        )

        # --------------------------------------------------
        # Update Execution State
        # --------------------------------------------------

        state["current_agent"] = agent_name

        state["current_agent_index"] = index + 1

        elapsed = time.perf_counter() - start

        logger.info(
            "AGENT COMPLETED: %s | %.2f seconds",
            agent_name,
            elapsed
        )

        logger.info(
            "Agent result length: %d characters",
            len(
                result.get(
                    "final_answer",
                    ""
                )
            )
        )

        logger.info("=" * 60)

        return state

    except Exception:

        elapsed = time.perf_counter() - start

        logger.exception(
            "AGENT FAILED: %s | %.2f seconds",
            agent_name,
            elapsed
        )

        logger.info("=" * 60)

        raise


# =========================================================
# Source Deduplication
# =========================================================

def _merge_sources(
    existing: list,
    new: list
) -> list:

    merged = []

    seen = set()

    for source in existing + new:

        if isinstance(source, dict):

            key = (
                source.get("document_name"),
                source.get("chunk_id")
            )

        else:

            key = str(source)

        if key in seen:

            continue

        seen.add(key)

        merged.append(source)

    return merged


# =========================================================
# Synthesizer
# =========================================================

def run_synthesizer(
    state: AgentState
) -> AgentState:

    start = time.perf_counter()

    logger.info("=" * 60)
    logger.info("SYNTHESIZER STARTED")

    result = synthesizer_agent.run(state)

    elapsed = time.perf_counter() - start

    logger.info(
        "SYNTHESIZER COMPLETED | %.2f seconds",
        elapsed
    )

    logger.info("=" * 60)

    return result


# =========================================================
# Planner Routing
# =========================================================

def route_after_planner(
    state: AgentState
) -> str:

    plan = state.get(
        "execution_plan",
        []
    )

    if not plan:

        logger.info(
            "Planner returned empty plan. Going to synthesizer."
        )

        return "synthesize"

    logger.info(
        "Planner routing to execute_agent"
    )

    return "execute_agent"


# =========================================================
# Agent Routing
# =========================================================

def route_after_agent(
    state: AgentState
) -> str:

    plan = state.get(
        "execution_plan",
        []
    )

    index = state.get(
        "current_agent_index",
        0
    )

    if index < len(plan):

        logger.info(
            "Agents remaining: %d",
            len(plan) - index
        )

        return "execute_agent"

    logger.info(
        "All agents completed. Routing to synthesizer."
    )

    return "synthesize"


# =========================================================
# Build Workflow
# =========================================================

workflow = StateGraph(
    AgentState
)


# =========================================================
# Nodes
# =========================================================

workflow.add_node(
    "planner",
    run_planner
)

workflow.add_node(
    "execute_agent",
    run_current_agent
)

workflow.add_node(
    "synthesize",
    run_synthesizer
)


# =========================================================
# Entry Point
# =========================================================

workflow.set_entry_point(
    "planner"
)


# =========================================================
# Planner Routing
# =========================================================

workflow.add_conditional_edges(

    "planner",

    route_after_planner,

    {
        "execute_agent": "execute_agent",
        "synthesize": "synthesize"
    }

)


# =========================================================
# Agent Routing
# =========================================================

workflow.add_conditional_edges(

    "execute_agent",

    route_after_agent,

    {
        "execute_agent": "execute_agent",
        "synthesize": "synthesize"
    }

)


# =========================================================
# Final Node
# =========================================================

workflow.add_edge(
    "synthesize",
    END
)


# =========================================================
# Compile
# =========================================================

graph = workflow.compile()

logger.info(
    "Phase 3 LangGraph compiled successfully"
)
