"""
Skill Gap Prompt

Builds the prompt for identifying
the skill gap between a Resume and
a Job Description.
"""


class SkillGapPrompt:

    @staticmethod
    def generate(
        resume_context: str,
        jd_context: str,
        question: str,
        ats_result: str = ""
    ) -> str:

        return f"""
You are a Skill Gap Analysis specialist.

USER QUESTION:
{question}

RESUME:
{resume_context}

JOB DESCRIPTION:
{jd_context}

PREVIOUS ATS ANALYSIS:
{ats_result}

Identify the skills that are missing or insufficient.

Use the ATS analysis as supporting context.

Do not blindly copy the ATS result.

Analyze the resume and job description yourself.

Clearly separate:

1. Missing technical skills
2. Missing tools or technologies
3. Missing experience
4. Missing domain knowledge
5. Recommended learning priorities

Do not invent skills or experience.

Return a clear structured analysis.
"""