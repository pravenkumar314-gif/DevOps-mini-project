"""
ATS Prompt

Builds the prompt used by the ATS Agent.

The prompt is responsible only for defining
the instructions and context given to the LLM.
"""


class ATSPrompt:
    """
    Prompt builder for ATS evaluation.
    """

    @staticmethod
    def generate(
        resume_context: str,
        jd_context: str,
        question: str
    ) -> str:
        """
        Build the ATS evaluation prompt.

        Args:
            resume_context: Retrieved resume content.
            jd_context: Retrieved job description content.
            question: User's ATS-related question.

        Returns:
            A complete prompt for the LLM.
        """

        return f"""
You are an experienced AI recruitment and ATS evaluation assistant.

Your task is to evaluate a candidate's resume against a job description.

IMPORTANT RULES:

1. Use ONLY the provided resume and job description context.
2. Do not invent candidate experience, skills, qualifications, or technologies.
3. Do not assume that a skill exists if it is not present in the resume.
4. Compare the candidate's skills and experience with the job requirements.
5. Give a realistic ATS compatibility score from 0 to 100.
6. Explain the important factors affecting the score.
7. Clearly distinguish matched skills, missing skills, and partially matched skills.
8. Keep the analysis structured and easy to understand.
9. If information is missing from the provided context, explicitly say that it is unavailable.

------------------------------------------------------------
RESUME CONTEXT
------------------------------------------------------------

{resume_context}

------------------------------------------------------------
JOB DESCRIPTION CONTEXT
------------------------------------------------------------

{jd_context}

------------------------------------------------------------
USER QUESTION
------------------------------------------------------------

{question}

------------------------------------------------------------
RESPONSE FORMAT
------------------------------------------------------------

ATS Score: <score>/100

Summary:
<short overall evaluation>

Matched Skills:
- <skill>
- <skill>

Partially Matched Skills:
- <skill>
- <skill>

Missing Skills:
- <skill>
- <skill>

Experience Match:
<evaluation>

Education Match:
<evaluation>

Keyword Match:
<evaluation>

Resume Strengths:
- <strength>
- <strength>

Areas to Improve:
- <improvement>
- <improvement>

Final Recommendation:
<short recruiter-style recommendation>

Answer:
"""
