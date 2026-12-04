"""
Phase 3 End-to-End Workflow Test

Tests:

Planner
→ Dynamic Agent Execution
→ Agent Result Preservation
→ Agent Context Passing
→ Synthesizer
"""
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

sys.path.append(str(PROJECT_ROOT))


from agents.graph import graph


def test_full_phase3_workflow():

    question = (
        "Analyze my resume against the job description, "
        "identify my skill gaps, suggest resume improvements, "
        "and prepare interview questions."
    )

    initial_state = {
        "question": question,

        "agent_results": [],

        "sources": [],

        "current_agent_index": 0,
    }

    result = graph.invoke(
        initial_state
    )

    # --------------------------------------------------
    # Basic State Checks
    # --------------------------------------------------

    assert result is not None

    assert result.get(
        "question"
    ) == question

    # --------------------------------------------------
    # Planner Checks
    # --------------------------------------------------

    execution_plan = result.get(
        "execution_plan",
        []
    )

    assert execution_plan, (
        "Planner did not create an execution plan."
    )

    print(
        "\nExecution Plan:"
    )

    print(
        execution_plan
    )

    # --------------------------------------------------
    # Agent Result Checks
    # --------------------------------------------------

    agent_results = result.get(
        "agent_results",
        []
    )

    assert agent_results, (
        "No agent results were produced."
    )

    print(
        "\nAgent Results:"
    )

    for agent_result in agent_results:

        print(
            f"\nAgent: "
            f"{agent_result.get('agent')}"
        )

        print(
            agent_result.get(
                "answer",
                ""
            )[:300]
        )

    # --------------------------------------------------
    # Result Count
    # --------------------------------------------------

    assert len(agent_results) == len(
        execution_plan
    ), (
        "Number of agent results does not "
        "match execution plan."
    )

    # --------------------------------------------------
    # Verify Each Agent
    # --------------------------------------------------

    executed_agents = [
        result.get("agent")
        for result in agent_results
    ]

    for agent_name in execution_plan:

        assert agent_name in executed_agents, (
            f"{agent_name} was planned "
            f"but did not execute."
        )

    # --------------------------------------------------
    # Synthesizer Check
    # --------------------------------------------------

    final_answer = result.get(
        "final_answer",
        ""
    )

    assert final_answer, (
        "Synthesizer did not produce "
        "a final answer."
    )

    print(
        "\nFinal Answer:"
    )

    print(
        final_answer
    )

    # --------------------------------------------------
    # Sources Check
    # --------------------------------------------------

    sources = result.get(
        "sources",
        []
    )

    print(
        f"\nTotal Sources: {len(sources)}"
    )

    # --------------------------------------------------
    # Final Success
    # --------------------------------------------------

    print(
        "\n✓ Phase 3 workflow completed successfully."
    )