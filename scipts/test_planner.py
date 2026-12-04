
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

sys.path.append(str(PROJECT_ROOT))
from agents.planner_agent import PlannerAgent


def test_planner_routes():

    planner = PlannerAgent()

    test_cases = [

        (
            "Analyze my resume against the job description "
            "and give me an ATS score.",
            [
                "resume",
                "jd",
                "ats",
            ]
        ),

        (
            "Identify the skill gaps between my resume "
            "and the job description.",
            [
                "resume",
                "jd",
                "skill_gap",
            ]
        ),

        (
            "Improve my resume for this job.",
            [
                "resume",
                "jd",
                "ats",
                "skill_gap",
                "rewrite",
            ]
        ),

        (
            "Prepare interview questions based on my resume "
            "and the job description.",
            [
                "resume",
                "jd",
                "skill_gap",
                "interview",
            ]
        ),

        (
            "Analyze my resume against the job description, "
            "identify my skill gaps, suggest resume improvements, "
            "and prepare interview questions.",
            [
                "resume",
                "jd",
                "ats",
                "skill_gap",
                "rewrite",
                "interview",
            ]
        ),
    ]

    for question, expected_plan in test_cases:

        state = {
            "question": question,
            "agent_results": [],
            "sources": [],
            "current_agent_index": 0,
        }

        result = planner.run(
            state
        )

        actual_plan = result[
            "execution_plan"
        ]

        print("\n" + "=" * 70)
        print("QUESTION:")
        print(question)

        print("\nEXPECTED:")
        print(expected_plan)

        print("\nACTUAL:")
        print(actual_plan)

        assert actual_plan == expected_plan
