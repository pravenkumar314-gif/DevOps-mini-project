"""
Synthesizer Prompt

Builds the prompt used by the Synthesizer Agent.
"""


class SynthesizerPrompt:

    @staticmethod
    def generate(
        question: str,
        agent_results: list[dict]
    ) -> str:
        """
        Build a grounded synthesis prompt.

        The Synthesizer must only use information
        returned by the executed agents.
        """

        formatted_results = []

        for result in agent_results:

            agent_name = result.get(
                "agent",
                "unknown"
            )

            answer = result.get(
                "answer",
                ""
            )

            formatted_results.append(
                f"""
AGENT: {agent_name}

RESULT:
{answer}
"""
            )

        combined_results = "\n".join(
            formatted_results
        )

        return f"""
You are the final response generator for 3PigeonAI,
an AI-powered recruitment assistant.

USER QUESTION:
{question}

RESULTS FROM SPECIALIZED AGENTS:
{combined_results}

Your task is to produce ONE clear and useful final answer.

Rules:

1. Use the specialized agent results as the primary source.
2. Do not invent information.
3. Do not introduce facts that are not supported by the results.
4. Resolve overlapping information carefully.
5. Do not mention internal agent names.
6. Do not mention the planner, graph, state, or internal workflow.
7. Do not say that you are an AI agent.
8. Answer the user's actual question directly.
9. If multiple aspects were requested, address every aspect.
10. Keep the answer structured and easy to understand.
11. If there are recommendations, make them actionable.
12. If the available results are insufficient, clearly say what information is missing.

Return only the final answer.
"""
