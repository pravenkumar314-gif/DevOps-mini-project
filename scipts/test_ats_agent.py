import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

sys.path.append(str(PROJECT_ROOT))
from agents.planner_agent import PlannerAgent


"""
Test ATS Agent
"""

from agents.ats_agent import ATSAgent


def test_ats_agent():

    question = (
        "Analyze my resume against the job description "
        "and give me an ATS score."
    )

    state = {
        "question": question,
        "agent_results": [],
        "sources": [],
        "current_agent_index": 0,
    }

    agent = ATSAgent()

    result = agent.run(
        state
    )

    print("\n" + "=" * 60)
    print("ATS TEST RESULT")
    print("=" * 60)

    print("\nAnswer:")
    print(
        result.get(
            "final_answer",
            ""
        )
    )

    print("\nSources:")
    print(
        result.get(
            "sources",
            []
        )
    )

    print("\nATS Result:")
    print(
        result.get(
            "ats_result",
            {}
        )
    )

    assert "final_answer" in result

    assert result["final_answer"]

    assert "ats_result" in result

    assert result["ats_result"]["agent"] == "ats"

    assert isinstance(
        result["ats_result"]["sources"],
        list
    )
