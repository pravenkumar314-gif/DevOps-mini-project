"""
Shared question definitions for the AI Recruiter workspace.

Each entry defines an icon, a short label, the exact prompt sent to
APIClient.ask_question(), and whether the question needs a Job Description
in addition to a Resume.

PRIMARY_QUESTIONS -> the 6 "Quick Analysis" cards above the chat.
SECONDARY_QUESTIONS -> kept for reference but not displayed.
The two lists are deliberately disjoint - nothing is shown in both places.
"""

PRIMARY_QUESTIONS = [
    {
        "icon": "🎯",
        "title": "ATS Match",
        "question": "Analyze my resume against the job description and give me an ATS score.",
        "requires_jd": True,
    },
    {
        "icon": "🧩",
        "title": "Skill Gaps",
        "question": "Identify my skill gaps for this job.",
        "requires_jd": True,
    },
    {
        "icon": "✍️",
        "title": "Resume Rewrite",
        "question": "Improve my resume for this job.",
        "requires_jd": True,
    },
    {
        "icon": "🎤",
        "title": "Interview Prep",
        "question": "Prepare interview questions based on my resume and the job description.",
        "requires_jd": True,
    },
    {
        "icon": "📄",
        "title": "Resume Summary",
        "question": "What are the strongest parts of my resume?",
        "requires_jd": False,
    },
    {
        "icon": "🧠",
        "title": "Projects to Highlight",
        "question": "Which of my projects or experiences should I highlight for this role?",
        "requires_jd": True,
    },
]

SECONDARY_QUESTIONS = [
    # Moved to PRIMARY_QUESTIONS: Resume Summary, Projects to Highlight
    # Kept for reference only - not displayed in UI
    {
        "icon": "💼",
        "title": "Job Requirements",
        "question": "What are the most important requirements in this job description?",
        "requires_jd": True,
    },
    {
        "icon": "✅",
        "title": "Eligibility",
        "question": "What are the eligibility requirements for this job, and do I meet them?",
        "requires_jd": True,
    },
    {
        "icon": "🏆",
        "title": "Certifications",
        "question": "What certifications would strengthen my profile?",
        "requires_jd": False,
    },
]

# Kept for anything that genuinely needs the full set (e.g. validation, counts).
ALL_QUESTIONS = PRIMARY_QUESTIONS + SECONDARY_QUESTIONS
