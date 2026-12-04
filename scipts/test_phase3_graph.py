
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

sys.path.append(str(PROJECT_ROOT))
"""

Phase 3 Graph Test

Tests the complete 3PigeonAI agent workflow:

Planner
    ↓
Specialized Agents
    ↓
Agent Results
    ↓
Synthesizer

External services such as NVIDIA and ChromaDB
are mocked so this test only checks orchestration.
"""

from agents.state import AgentState
import agents.graph as graph


# =========================================================
# Fake Agent
# =========================================================

class FakeAgent:

    def __init__(self, name):
        self.name = name

    def run(self, state):
        return {
            **state,
            "final_answer": f"{self.name} completed successfully.",
            "sources": [
                {
                    "document_name": f"{self.name}.pdf",
                    "chunk_id": 1
                }
            ]
        }


# =========================================================
# Test Graph Workflow
# =========================================================

def test_phase3_graph_workflow(monkeypatch):

    # -----------------------------------------------------
    # Replace real agents with fake agents
    # -----------------------------------------------------

    monkeypatch.setattr(
        graph,
        "resume_agent",
        FakeAgent("resume")
    )

    monkeypatch.setattr(
        graph,
        "jd_agent",
        FakeAgent("jd")
    )

    monkeypatch.setattr(
        graph,
        "ats_agent",
        FakeAgent("ats")
    )

    monkeypatch.setattr(
        graph,
        "skill_gap_agent",
        FakeAgent("skill_gap")
    )

    monkeypatch.setattr(
        graph,
        "rewrite_agent",
        FakeAgent("rewrite")
    )

    monkeypatch.setattr(
        graph,
        "interview_agent",
        FakeAgent("interview")
    )

    # -----------------------------------------------------
    # Fake planner
    # -----------------------------------------------------

    def fake_planner(state):

        state["execution_plan"] = [
            "resume",
            "jd",
            "ats",
            "skill_gap",
            "rewrite",
            "interview"
        ]

        state["current_agent_index"] = 0

        return state

    monkeypatch.setattr(
        graph,
        "planner",
        type(
            "FakePlanner",
            (),
            {
                "run": staticmethod(fake_planner)
            }
        )()
    )

    # -----------------------------------------------------
    # Fake synthesizer
    # -----------------------------------------------------

    def fake_synthesizer(state):

        state["final_answer"] = (
            "Final synthesized answer."
        )

        return state

    monkeypatch.setattr(
        graph,
        "synthesizer_agent",
        type(
            "FakeSynthesizer",
            (),
            {
                "run": staticmethod(fake_synthesizer)
            }
        )()
    )

    # -----------------------------------------------------
    # Initial State
    # -----------------------------------------------------

    state: AgentState = {

        "question": (
            "Analyze my resume against the "
            "job description and prepare me."
        ),

        "agent_results": [],

        "sources": [],

        "current_agent_index": 0
    }

    # -----------------------------------------------------
    # Run Graph
    # -----------------------------------------------------

    result = graph.graph.invoke(state)

    # =====================================================
    # Assertions
    # =====================================================

    assert result["execution_plan"] == [
        "resume",
        "jd",
        "ats",
        "skill_gap",
        "rewrite",
        "interview"
    ]

    assert result["current_agent_index"] == 6

    assert len(
        result["agent_results"]
    ) == 6

    assert result["final_answer"] == (
        "Final synthesized answer."
    )

    # -----------------------------------------------------
    # Verify agent execution order
    # -----------------------------------------------------

    executed_agents = [
        item["agent"]
        for item in result["agent_results"]
    ]

    assert executed_agents == [
        "resume",
        "jd",
        "ats",
        "skill_gap",
        "rewrite",
        "interview"
    ]

    # -----------------------------------------------------
    # Verify sources were collected
    # -----------------------------------------------------

    assert len(result["sources"]) == 6
