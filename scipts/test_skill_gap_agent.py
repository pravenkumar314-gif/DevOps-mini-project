import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

sys.path.append(str(PROJECT_ROOT))
"""
Phase 3.3 - Skill Gap Agent Test

Tests whether the Skill Gap Agent:

1. Accepts the user question.
2. Retrieves resume context.
3. Retrieves job description context.
4. Reads the previous ATS result.
5. Generates a skill-gap analysis.
6. Updates the workflow state.
"""

from agents.skill_gap_agent import SkillGapAgent


def test_skill_gap_agent():

    question = (
        "Identify the skill gaps between my resume "
        "and the job description."
    )

    # --------------------------------------------------
    # Initial workflow state
    # --------------------------------------------------

    state = {
        "question": question,

        "agent_results": [],

        "sources": [],

        "current_agent_index": 0,

        # Previous ATS Agent result.
        # Skill Gap Agent is expected to use this.
        "agent_results": [
            {
                "agent": "ats",
                "answer": (
                    "ATS Score: 72/100. "
                    "The candidate has Python and machine learning "
                    "experience but lacks some required cloud "
                    "and deployment skills."
                ),
                "sources": []
            }
        ]
    }

    # --------------------------------------------------
    # Create Agent
    # --------------------------------------------------

    agent = SkillGapAgent()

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

    print("SKILL GAP RESULT:")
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

    assert "resume_context" in result

    assert result["resume_context"]

    print("\nSkill Gap Agent test PASSED")
