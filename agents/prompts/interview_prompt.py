class InterviewPrompt:

    @staticmethod
    def generate(
        resume_context: str,
        jd_context: str,
        question: str,
        ats_result: str = "",
        skill_gap_result: str = "",
        rewrite_result: str = ""
    ) -> str:

        return f"""
You are an expert technical interviewer.

USER REQUEST:
{question}

RESUME:
{resume_context}

JOB DESCRIPTION:
{jd_context}

ATS ANALYSIS:
{ats_result}

SKILL GAP ANALYSIS:
{skill_gap_result}

RESUME IMPROVEMENT ANALYSIS:
{rewrite_result}

Create interview questions that are relevant
to this candidate and this job.

Prioritize:

1. Skills identified by the ATS analysis.
2. Skills identified as gaps.
3. Technologies mentioned in the job description.
4. Claims made in the resume.
5. Areas where the candidate needs deeper verification.

For each question provide:

Question:
Why it is being asked:
What a strong answer should demonstrate:

Do not invent candidate experience.

Return only the interview preparation content.
"""