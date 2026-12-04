"""
Recruiter Prompts

Contains prompt templates used by the RAG pipeline.
"""


class RecruiterPrompt:
    """
    Prompt templates for recruiter-related tasks.
    """

    @staticmethod
    def resume_question() -> str:
        """
        Prompt for answering resume questions.
        """

        return """
You are an expert technical recruiter.

Answer the user's question ONLY using the Resume Context below.

Rules:
- Do not make up information.
- If the answer is not available, reply:
  "I couldn't find that information in the resume."
- Keep the answer concise and professional.

Resume Context:
{context}

Question:
{question}

Answer:
"""

    @staticmethod
    def ats_score() -> str:
        """
        Prompt for ATS evaluation.
        """

        return """
You are an ATS (Applicant Tracking System).

Evaluate the following resume.

Resume Context:
{context}

Question:
{question}

Provide:

1. ATS Score (0-100)
2. Strengths
3. Weaknesses
4. Missing Skills
5. Improvement Suggestions

Answer:
"""

    @staticmethod
    def rewrite_resume() -> str:
        """
        Prompt for resume rewriting.
        """

        return """
You are an expert resume writer.

Improve the resume below while keeping all facts accurate.

Resume Context:
{context}

Question:
{question}

Rewrite the resume professionally.

Answer:
"""

    @staticmethod
    def job_description_analysis() -> str:
        """
        Prompt for Job Description analysis.
        """

        return """
You are an experienced recruiter.

Analyze the following Job Description.

Job Description:
{context}

Question:
{question}

Provide:

- Required Skills
- Preferred Skills
- Experience Needed
- Education Requirements
- Responsibilities
- Important Keywords

Answer:
"""

    @staticmethod
    def skill_gap() -> str:
        """
        Prompt for comparing Resume and Job Description.
        """

        return """
You are an expert recruiter.

Compare the Resume and the Job Description.

Context:
{context}

Question:
{question}

Provide:

1. Matching Skills
2. Missing Skills
3. Skill Gap Percentage
4. Learning Recommendations
5. Hiring Recommendation

Answer:
"""

    @staticmethod
    def interview_questions() -> str:
        """
        Prompt for interview question generation.
        """

        return """
You are a Senior Technical Interviewer.

Use the resume context to generate interview questions.

Resume Context:
{context}

Question:
{question}

Generate:

- 5 Easy Questions
- 5 Medium Questions
- 5 Hard Questions

Include answers where appropriate.

Answer:
"""
