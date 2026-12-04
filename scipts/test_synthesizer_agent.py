import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

sys.path.append(str(PROJECT_ROOT))

from agents.synthesizer_agent import SynthesizerAgent


def test_synthesizer_agent():

    question = (
        "Analyze my resume against the job description, "
        "identify my skill gaps, suggest resume improvements, "
        "and prepare interview questions."
    )

    state = {
        "question": question,

        "agent_results": [
            {
                "agent": "resume",
                "answer": (
                    "The candidate has Python, SQL, "
                    "machine learning and RAG experience."
                )
            },
            {
                "agent": "jd",
                "answer": (
                    "The job requires Python, SQL, "
                    "machine learning and cloud experience."
                )
            },
            {
                "agent": "ats",
                "answer": (
                    "ATS score: 78/100."
                )
            },
            {
                "agent": "skill_gap",
                "answer": (
                    "The main gap is cloud experience."
                )
            },
            {
                "agent": "rewrite",
                "answer": (
                    "Resume should emphasize Python, SQL "
                    "and machine learning experience."
                )
            },
            {
                "agent": "interview",
                "answer": (
                    "Prepare questions around Python, "
                    "SQL, machine learning and cloud."
                )
            }
        ],

        "sources": [],
        "current_agent_index": 0,
    }

    agent = SynthesizerAgent()

    result = agent.run(state)

    print("\n" + "=" * 70)
    print("SYNTHESIZER RESULT")
    print("=" * 70)

    print(result["final_answer"])

    assert "final_answer" in result

    assert result["final_answer"]

    assert isinstance(
        result["final_answer"],
        str
    )
