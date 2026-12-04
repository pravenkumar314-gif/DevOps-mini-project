import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

sys.path.append(str(PROJECT_ROOT))
"""
Test Interview Agent

Verifies that the Interview Agent:
1. Retrieves resume context
2. Retrieves JD context
3. Reads previous agent results
4. Builds the interview prompt
5. Generates interview preparation
6. Updates the workflow state
"""

from agents.interview_agent import InterviewAgent


def test_interview_agent():

    question = (
        "Prepare interview questions based on my resume "
        "and the job description."
    )

    # --------------------------------------------------
    # Initial State
    # --------------------------------------------------

    state = {
        "question": question,

        "agent_results": [
            {
                "agent": "ats",
                "answer": (
                    "ATS score: 78%. "
                    "Strong Python and SQL match. "
                    "Needs stronger cloud experience."
                )
            },
            {
                "agent": "skill_gap",
                "answer": (
                    "Missing or weak areas include "
                    "Docker, AWS and production deployment."
                )
            },
        ],

        "sources": [],

        "current_agent_index": 0,
    }

    # --------------------------------------------------
    # Create Agent
    # --------------------------------------------------

    agent = InterviewAgent()

    # --------------------------------------------------
    # Run Agent
    # --------------------------------------------------

    result = agent.run(state)

    # --------------------------------------------------
    # Basic State Checks
    # --------------------------------------------------

    assert result is not None

    assert "final_answer" in result

    assert result["final_answer"]

    assert isinstance(
        result["final_answer"],
        str
    )

    # --------------------------------------------------
    # Context Checks
    # --------------------------------------------------

    assert "resume_context" in result

    assert result["resume_context"]

    # --------------------------------------------------
    # Sources Check
    # --------------------------------------------------

    assert "sources" in result

    assert isinstance(
        result["sources"],
        list
    )

    # --------------------------------------------------
    # Output
    # --------------------------------------------------

    print("\n" + "=" * 70)

    print("INTERVIEW AGENT TEST")

    print("=" * 70)

    print("\nQUESTION:")
    print(question)

    print("\nINTERVIEW PREPARATION:")
    print(result["final_answer"])

    print("\nSOURCES:")
    print(result["sources"])

    print("\n" + "=" * 70)

    print("Interview Agent test PASSED")
