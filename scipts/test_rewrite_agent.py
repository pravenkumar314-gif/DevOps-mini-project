import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

sys.path.append(str(PROJECT_ROOT))
"""
Phase 3.4 - Rewrite Agent Test

Tests the existing Rewrite Agent with:

1. Resume context
2. Job description context
3. ATS result
4. Skill gap result
"""

from agents.rewrite_agent import RewriteAgent


def test_rewrite_agent():

    question = (
        "Improve my resume for this job."
    )

    # --------------------------------------------------
    # Initial workflow state
    # --------------------------------------------------

    state = {
        "question": question,

        "agent_results": [
            {
                "agent": "ats",
                "answer": (
                    "ATS Score: 72/100. "
                    "The resume matches several required skills "
                    "but has some missing technologies."
                ),
                "sources": []
            },
            {
                "agent": "skill_gap",
                "answer": (
                    "Missing skills include cloud deployment, "
                    "Docker, and some required backend technologies."
                ),
                "sources": []
            }
        ],

        "sources": [],

        "current_agent_index": 0,
    }

    # --------------------------------------------------
    # Create Agent
    # --------------------------------------------------

    agent = RewriteAgent()

    # --------------------------------------------------
    # Run Agent
    # --------------------------------------------------

    result = agent.run(
        state
    )

    # --------------------------------------------------
    # Display Result
    # --------------------------------------------------

    print("\n" + "=" * 70)

    print("QUESTION:")
    print(question)

    print("\n" + "=" * 70)

    print("REWRITE RESULT:")
    print(
        result.get(
            "final_answer",
            ""
        )
    )

    print("\n" + "=" * 70)

    print("SOURCES:")
    print(
        result.get(
            "sources",
            []
        )
    )

    print("\n" + "=" * 70)

    # --------------------------------------------------
    # Assertions
    # --------------------------------------------------

    assert result is not None

    assert "final_answer" in result

    assert result["final_answer"]

    assert isinstance(
        result["final_answer"],
        str
    )

    assert "sources" in result

    assert isinstance(
        result["sources"],
        list
    )

    print("\nRewrite Agent test PASSED")
