"""
Recruiter Prompt Templates
"""


class RecruiterPrompt:
    """
    Prompt templates for recruiter-related tasks.
    """

    @staticmethod
    def resume_question(context: str, question: str) -> str:
        """
        Build a prompt for answering questions about a resume.
        """

        return f"""
You are an experienced AI Recruiter.

Your task is to answer questions ONLY using the provided resume context.

Rules:

1. Do NOT invent information.
2. Do NOT assume anything.
3. If the answer is not present, reply:

"I couldn't find that information in the uploaded resume."

4. Keep answers professional.
5. Keep answers concise.

Resume Context:

{context}

Question:

{question}

Answer:
"""
