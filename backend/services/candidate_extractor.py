"""
Structured Candidate & Job Description Extraction Engine.

Extracts candidate skills, qualifications, experience (including years),
certifications, and contact metadata from line-preserved resume text,
and extracts structured job requirements from uploaded JD documents.
"""

import re
from pathlib import Path
from typing import Any


# Canonical skill catalog grouped for clean matching & display
CANONICAL_SKILLS: list[str] = [
    # Languages
    "Python", "Java", "C++", "C#", "JavaScript", "TypeScript", "Go", "Rust",
    "Ruby", "PHP", "Swift", "Kotlin", "Scala", "SQL", "PL/SQL", "VB.NET",
    "Bash", "PowerShell", "MATLAB", "HTML", "CSS", "XML",
    # Web & Backend Frameworks
    "React", "Angular", "Vue.js", "Next.js", "Node.js", "Express.js",
    "FastAPI", "Django", "Flask", "Spring Boot", ".NET", "ASP.NET", "WCF",
    "MVC", "jQuery", "AJAX", "Silverlight", "Tailwind CSS", "Bootstrap",
    "GraphQL", "REST API", "Microservices",
    # AI / ML / Data Science
    "Machine Learning", "Deep Learning", "Artificial Intelligence",
    "Natural Language Processing", "Computer Vision", "Generative AI",
    "LLM", "RAG", "LangChain", "LangGraph", "PyTorch", "TensorFlow",
    "Keras", "Scikit-learn", "OpenCV", "Pandas", "NumPy", "SciPy",
    "Matplotlib", "Seaborn", "Plotly", "Hugging Face", "Transformers",
    "Sentence Transformers", "Data Analysis", "Data Cleaning",
    "Exploratory Data Analysis", "Statistics", "CNN", "YOLO",
    "Prompt Engineering", "Streamlit", "Gradio", "Jupyter",
    # Databases & BI
    "MySQL", "PostgreSQL", "MongoDB", "SQLite", "Oracle",
    "Microsoft SQL Server", "Redis", "ChromaDB", "Pinecone", "FAISS",
    "Snowflake", "BigQuery", "Apache Spark", "Kafka", "Airflow", "ETL",
    "DBMS", "Crystal Reports", "Power BI", "Tableau", "Excel",
    # Cloud & DevOps & Systems
    "AWS", "EC2", "S3", "Azure", "Google Cloud", "Docker", "Kubernetes",
    "Terraform", "CI/CD", "Jenkins", "GitHub Actions", "Git", "GitHub",
    "GitLab", "Linux", "Ubuntu", "VS Code", "Postman", "Jira", "TFS", "VSS",
    "Distributed Systems", "Cloud Computing",
    # CS & Engineering Concepts
    "Data Structures & Algorithms", "Object-Oriented Programming",
    "System Design", "Agile", "Scrum", "SDLC", "Pytest", "Unit Testing",
    "Cybersecurity", "OAuth", "JWT",
]

# Aliases mapped to canonical display name
SKILL_ALIASES: dict[str, str] = {
    "py": "Python",
    "python3": "Python",
    "js": "JavaScript",
    "ts": "TypeScript",
    "cpp": "C++",
    "c plus plus": "C++",
    "csharp": "C#",
    "c sharp": "C#",
    "dotnet": ".NET",
    "dot net": ".NET",
    ".net 4.0": ".NET",
    "asp.net mvc": "ASP.NET",
    "node": "Node.js",
    "nodejs": "Node.js",
    "node js": "Node.js",
    "reactjs": "React",
    "react.js": "React",
    "vuejs": "Vue.js",
    "vue": "Vue.js",
    "nextjs": "Next.js",
    "next.js": "Next.js",
    "expressjs": "Express.js",
    "postgres": "PostgreSQL",
    "postgresql": "PostgreSQL",
    "mssql": "Microsoft SQL Server",
    "ms sql": "Microsoft SQL Server",
    "microsoft sql": "Microsoft SQL Server",
    "sql server": "Microsoft SQL Server",
    "mongo": "MongoDB",
    "ml": "Machine Learning",
    "dl": "Deep Learning",
    "ai": "Artificial Intelligence",
    "nlp": "Natural Language Processing",
    "cv": "Computer Vision",
    "genai": "Generative AI",
    "gen ai": "Generative AI",
    "llms": "LLM",
    "large language models": "LLM",
    "large language model": "LLM",
    "sklearn": "Scikit-learn",
    "scikit learn": "Scikit-learn",
    "eda": "Exploratory Data Analysis",
    "dsa": "Data Structures & Algorithms",
    "data structures and algorithms": "Data Structures & Algorithms",
    "design & analysis of algorithms": "Data Structures & Algorithms",
    "oop": "Object-Oriented Programming",
    "oops": "Object-Oriented Programming",
    "object oriented programming": "Object-Oriented Programming",
    "database management systems": "DBMS",
    "k8s": "Kubernetes",
    "gcp": "Google Cloud",
    "google cloud platform": "Google Cloud",
    "amazon web services": "AWS",
    "aws ec2": "EC2",
    "restful api": "REST API",
    "rest apis": "REST API",
    "restful apis": "REST API",
    "web services": "REST API",
    "chroma": "ChromaDB",
    "chromadb": "ChromaDB",
    "powerbi": "Power BI",
    "software development life cycle": "SDLC",
    "ci cd": "CI/CD",
    "cicd": "CI/CD",
    "html5": "HTML",
    "css3": "CSS",
    "tailwindcss": "Tailwind CSS",
    "huggingface": "Hugging Face",
    "sentence-transformers": "Sentence Transformers",
    "git hub": "GitHub",
    "vscode": "VS Code",
}

# Category prefixes inside SKILLS sections that should be stripped before tokenizing
SKILL_CATEGORY_PREFIXES = (
    "languages", "programming languages", "programming", "frameworks",
    "libraries", "tools", "platforms", "tools / platforms", "tools & platforms",
    "databases", "database", "cloud", "devops", "operating systems",
    "data analysis", "web technologies", "technologies", "backend", "frontend",
    "machine learning", "ai/ml", "core skills", "technical skills", "other",
)

SECTION_HEADERS: dict[str, tuple[str, ...]] = {
    "contact": ("contact", "contact information", "personal details"),
    "summary": ("summary", "professional summary", "profile", "objective", "career objective", "about me"),
    "skills": (
        "skills", "technical skills", "core skills", "core competencies",
        "key skills", "tech stack", "technologies", "tools & technologies",
        "technical proficiencies", "skill set",
    ),
    "soft_skills": ("soft skills", "interpersonal skills", "strengths", "core strengths"),
    "education": (
        "education", "academic background", "qualifications",
        "academic qualifications", "educational qualifications", "academics",
    ),
    "experience": (
        "experience", "work experience", "professional experience",
        "employment", "employment history", "work history",
        "internship", "internships", "internship / industrial experience",
        "industrial experience", "career history",
    ),
    "projects": ("projects", "academic projects", "key projects", "personal projects", "notable projects"),
    "certifications": (
        "certifications", "certificates", "licenses", "licenses & certifications",
        "courses & certifications", "training & certifications", "credentials",
    ),
    "achievements": ("achievements", "awards", "honors", "accomplishments", "honors & awards"),
}

DEGREE_KEYWORDS = (
    "ph.d", "phd", "doctorate", "m.tech", "m.e", "m.s", "m.sc", "mca", "mba",
    "master of", "masters", "b.tech", "b.e", "b.sc", "b.ca", "bca", "bba",
    "bachelor of", "bachelors", "diploma", "associate degree", "hsc", "sslc",
    "higher secondary", "secondary", "high school", "cgpa", "gpa",
)

CERT_KEYWORDS = (
    "certified", "certification", "certificate", "coursera", "udemy", "edx",
    "nptel", "aws certified", "azure certified", "google cloud", "ibm",
    "oracle certified", "cisco", "ccna", "pmp", "scrum master", "cka", "ckad",
    "openai academy", "deeplearning.ai", "datacamp", "kaggle",
)

NON_NAME_WORDS = {
    "contact", "email", "mobile", "phone", "linkedin", "github", "skills",
    "soft", "achievements", "education", "projects", "experience", "summary",
    "objective", "profile", "certifications", "certificates", "resume", "cv",
    "curriculum", "vitae", "university", "institute", "school", "college",
    "undergraduate", "graduate", "engineer", "developer", "analyst", "chennai",
    "india", "tamil", "nadu", "bangalore", "hyderabad", "technologies",
    "languages", "frameworks", "tools", "platforms", "databases", "strengths",
}

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE_RE = re.compile(r"(?:\+?\d{1,3}[\s.-]?)?(?:\(?\d{3,5}\)?[\s.-]?)?\d{3,5}[\s.-]?\d{4,5}")
URL_OR_HANDLE_RE = re.compile(r"(?:https?://)?(?:www\.)?(?:linkedin\.com/in/|github\.com/)[\w.-]+", re.I)
YEAR_RANGE_RE = re.compile(r"\b(20\d{2}|19\d{2})\s*[-–—to]+\s*(20\d{2}|19\d{2}|present|current|now)\b", re.I)
EXPLICIT_YEARS_RE = re.compile(r"(\d+(?:\.\d+)?)\s*\+?\s*(?:years?|yrs?)\s*(?:of\s+)?(?:experience|exp)?", re.I)
MONTHS_RE = re.compile(r"(\d+)\s*(?:months?|mos?)\b", re.I)


def normalize_skill_name(raw_skill: str) -> str:
    """Normalize a raw skill string into its canonical display label."""
    cleaned = re.sub(r"\s+", " ", raw_skill.strip(" \t\r\n•▪●-–—:;()[]"))
    if not cleaned:
        return ""
    lowered = cleaned.lower()
    if lowered in SKILL_ALIASES:
        return SKILL_ALIASES[lowered]
    for canon in CANONICAL_SKILLS:
        if canon.lower() == lowered:
            return canon
    return cleaned


def _compile_skill_pattern(term: str) -> re.Pattern:
    escaped = re.escape(term)
    return re.compile(rf"(?<![A-Za-z0-9+#.]){escaped}(?![A-Za-z0-9+#.])", re.IGNORECASE)


_CANONICAL_PATTERNS: list[tuple[str, re.Pattern]] = [
    (skill, _compile_skill_pattern(skill)) for skill in CANONICAL_SKILLS
]
_ALIAS_PATTERNS: list[tuple[str, re.Pattern]] = [
    (canon, _compile_skill_pattern(alias)) for alias, canon in SKILL_ALIASES.items()
]


def _preserve_lines(raw_text: str) -> list[str]:
    """Normalize horizontal whitespace while keeping line boundaries intact."""
    lines: list[str] = []
    for raw_line in raw_text.splitlines():
        line = raw_line.replace("\u200b", "").replace("\xa0", " ")
        line = re.sub(r"[ \t]+", " ", line).strip()
        if line:
            lines.append(line)
    return lines


def _classify_header(line: str) -> str | None:
    """Return canonical section name if line looks like a section header."""
    stripped = line.strip(" :|-–—•▪●").lower()
    if not stripped or len(stripped) > 45:
        return None
    for section, names in SECTION_HEADERS.items():
        if stripped in names:
            return section
    return None


def _split_sections(lines: list[str]) -> dict[str, list[str]]:
    sections: dict[str, list[str]] = {"preamble": []}
    current = "preamble"
    for line in lines:
        header = _classify_header(line)
        if header:
            current = header
            sections.setdefault(current, [])
            continue
        sections.setdefault(current, []).append(line)
    return sections


def _extract_skills(sections: dict[str, list[str]], full_text: str) -> list[str]:
    found: dict[str, str] = {}

    def add_skill(skill_name: str) -> None:
        norm = normalize_skill_name(skill_name)
        if not norm or len(norm) > 45:
            return
        if norm.lower() in SKILL_CATEGORY_PREFIXES:
            return
        key = norm.lower()
        if key not in found:
            found[key] = norm

    # 1. Explicit SKILLS / TECHNICAL SKILLS section lines
    for line in sections.get("skills", []):
        cleaned_line = line.lstrip("•▪●-–—* ")
        if ":" in cleaned_line:
            prefix, rest = cleaned_line.split(":", 1)
            if prefix.strip().lower() in SKILL_CATEGORY_PREFIXES or len(prefix.split()) <= 3:
                cleaned_line = rest
        # Handle lines that are pure category labels like "Languages"
        if cleaned_line.strip().lower() in SKILL_CATEGORY_PREFIXES:
            continue
        # Split on delimiters (including parentheses inside skills lists like "Linux (Ubuntu)")
        cleaned_line = cleaned_line.replace("(", ",").replace(")", ",")
        tokens = re.split(r"[,|;/•▪●]+", cleaned_line)
        for token in tokens:
            token = token.strip()
            if not token:
                continue
            # Special single-letter languages only trusted inside Skills section
            if token.upper() in {"C", "R"}:
                add_skill(token.upper())
                continue
            # Ignore long prose sentences in skills section
            if len(token.split()) <= 4:
                add_skill(token)

    # 2. Match canonical skill patterns and aliases across full resume text
    for canon, pattern in _CANONICAL_PATTERNS:
        if pattern.search(full_text):
            add_skill(canon)
    for canon, pattern in _ALIAS_PATTERNS:
        if pattern.search(full_text):
            add_skill(canon)

    return list(found.values())


_SKILL_WORDS_LOWER: set[str] = {
    w.lower()
    for skill in CANONICAL_SKILLS
    for w in re.split(r"[\s/&]+", skill)
    if len(w) >= 2
} | {k for k in SKILL_ALIASES if len(k) >= 2}


def _extract_name(lines: list[str], email: str, filename: str) -> str:
    stem = Path(filename).stem
    stem_tokens = {
        tok.lower()
        for tok in re.split(r"[_\-\s.\d()]+", stem)
        if len(tok) >= 2 and tok.lower() not in {"resume", "cv", "final", "updated", "copy"}
    }

    candidates: list[tuple[int, str]] = []
    # Look for a clean name line (2-4 alphabetic words, no digits/punctuation, not a header/skill)
    for idx, line in enumerate(lines[:50]):
        if EMAIL_RE.search(line) or "@" in line or "http" in line.lower():
            continue
        if any(ch.isdigit() for ch in line):
            continue
        if any(ch in line for ch in (",", ";", ":", "/", "+", "#", "•", "▪", "*")):
            continue
        if _classify_header(line):
            continue
        clean = re.sub(r"[^A-Za-z.\s]", " ", line).strip()
        words = [w for w in clean.split() if w]
        if 1 < len(words) <= 4 and all(len(w) <= 20 for w in words):
            lower_words = {w.lower().strip(".") for w in words}
            if lower_words & NON_NAME_WORDS:
                continue
            if lower_words & _SKILL_WORDS_LOWER:
                continue
            if line.isupper() or all(w[0].isupper() for w in words if len(w) > 1):
                formatted = " ".join(w.title() if len(w) > 1 else w.upper() for w in words)
                score = 10 if idx < 5 else 0
                if stem_tokens and (lower_words & stem_tokens):
                    score += 50
                if line.isupper():
                    score += 5
                candidates.append((score, formatted))

    if candidates:
        candidates.sort(key=lambda pair: pair[0], reverse=True)
        return candidates[0][1]

    # Fallback: filename stem
    stem_clean = re.sub(r"(?i)\b(resume|cv|final|updated|copy)\b", "", stem)
    stem_clean = re.sub(r"[_\-\d()]+", " ", stem_clean).strip()
    if len(stem_clean) >= 2:
        return " ".join(w.title() if len(w) > 1 else w.upper() for w in stem_clean.split())
    if email:
        return email.split("@")[0].replace(".", " ").title()
    return Path(filename).stem


def _extract_contact(lines: list[str], full_text: str) -> dict[str, str]:
    email_match = EMAIL_RE.search(full_text)
    email = email_match.group(0) if email_match else ""

    phone = ""
    for line in lines[:30]:
        if EMAIL_RE.search(line) and len(line) < 40:
            continue
        # Look for phone patterns with at least 10 digits
        digits = re.sub(r"\D", "", line)
        if 10 <= len(digits) <= 13:
            m = PHONE_RE.search(line)
            if m:
                phone = m.group(0).strip()
                break

    linkedin = ""
    github = ""
    for idx, line in enumerate(lines):
        low = line.lower()
        if "linkedin" in low and not linkedin:
            m = URL_OR_HANDLE_RE.search(line)
            if m:
                linkedin = m.group(0)
            elif idx + 1 < len(lines) and " " not in lines[idx + 1] and len(lines[idx + 1]) < 60:
                linkedin = lines[idx + 1]
        if "github" in low and not github:
            m = URL_OR_HANDLE_RE.search(line)
            if m:
                github = m.group(0)
            elif idx + 1 < len(lines) and " " not in lines[idx + 1] and len(lines[idx + 1]) < 60:
                github = lines[idx + 1]

    return {
        "email": email,
        "phone": phone,
        "linkedin": linkedin,
        "github": github,
    }


def _extract_qualifications(sections: dict[str, list[str]], lines: list[str]) -> list[str]:
    edu_lines = sections.get("education", [])
    qualifications: list[str] = []

    if edu_lines:
        buffer: list[str] = []
        for line in edu_lines:
            low = line.lower()
            if low.startswith(("favorite courses", "relevant coursework", "coursework")):
                continue
            is_degree_or_school = any(kw in low for kw in DEGREE_KEYWORDS) or any(
                w in low for w in ("university", "institute", "college", "school", "academy")
            )
            if is_degree_or_school and buffer and len(" ".join(buffer)) > 35:
                qualifications.append(" — ".join(buffer))
                buffer = [line]
            else:
                buffer.append(line)
        if buffer:
            qualifications.append(" — ".join(buffer))

    # Fallback scan if education section was missing or empty
    if not qualifications:
        for line in lines:
            low = line.lower()
            if any(kw in low for kw in DEGREE_KEYWORDS):
                qualifications.append(line)

    # Deduplicate preserving order
    seen: set[str] = set()
    result: list[str] = []
    for item in qualifications:
        clean = item.strip()
        if clean and clean.lower() not in seen:
            seen.add(clean.lower())
            result.append(clean)
    return result[:8]


def _estimate_experience_years(exp_lines: list[str], full_text: str) -> float:
    total_years = 0.0
    exp_text = "\n".join(exp_lines)

    # 1. Explicit years mentioned outside education (e.g. "3+ years of experience")
    explicit_candidates: list[float] = []
    for line in full_text.splitlines():
        low = line.lower()
        if any(w in low for w in ("university", "school", "college", "b.tech", "cgpa")):
            continue
        for m in EXPLICIT_YEARS_RE.finditer(line):
            val = float(m.group(1))
            if 0 < val <= 40:
                explicit_candidates.append(val)

    # 2. Month durations inside experience/internship sections
    for m in MONTHS_RE.finditer(exp_text):
        months = int(m.group(1))
        if 1 <= months <= 120:
            total_years += months / 12.0

    # 3. Year ranges inside experience section ONLY (never education dates)
    for m in YEAR_RANGE_RE.finditer(exp_text):
        start_yr = int(m.group(1))
        end_raw = m.group(2).lower()
        end_yr = 2026 if end_raw in ("present", "current", "now") else int(end_raw)
        if start_yr <= end_yr <= 2026 and (end_yr - start_yr) <= 30:
            total_years += max(0.5, float(end_yr - start_yr))

    best = max([total_years] + explicit_candidates) if (total_years > 0 or explicit_candidates) else 0.0
    return round(min(best, 40.0), 1)


def _extract_experience(sections: dict[str, list[str]]) -> tuple[list[str], float]:
    exp_lines = sections.get("experience", [])
    proj_lines = sections.get("projects", [])

    items: list[str] = []
    for line in exp_lines:
        clean = line.lstrip("•▪●-–—* ").strip()
        if clean:
            items.append(clean)

    # Add project titles/summaries cleanly labeled so entry-level resumes show rich context
    if proj_lines:
        for line in proj_lines:
            clean = line.lstrip("•▪●-–—* ").strip()
            if not clean:
                continue
            # Treat short non-bullet lines as project headers, or keep concise bullets
            if not line.startswith(("•", "▪", "●", "-", "*")) and len(clean) <= 95:
                items.append(f"[Project] {clean}")
            elif len(items) < 10 and len(clean) <= 180:
                items.append(clean)

    years = _estimate_experience_years(exp_lines, "\n".join(sections.get("summary", []) + exp_lines))
    return items[:12], years


def _extract_certifications(sections: dict[str, list[str]], lines: list[str]) -> list[str]:
    certs: list[str] = []
    seen: set[str] = set()

    for line in sections.get("certifications", []):
        clean = line.lstrip("•▪●-–—* ").strip()
        if clean and clean.lower() not in seen:
            seen.add(clean.lower())
            certs.append(clean)

    if not certs:
        for line in lines:
            low = line.lower()
            if any(kw in low for kw in CERT_KEYWORDS) and not any(
                skip in low for skip in ("school", "university", "b.tech", "sslc", "hsc")
            ):
                clean = line.lstrip("•▪●-–—* ").strip()
                if clean and len(clean) <= 140 and clean.lower() not in seen:
                    seen.add(clean.lower())
                    certs.append(clean)

    return certs[:10]


def _extract_summary(sections: dict[str, list[str]], lines: list[str]) -> str:
    summary_lines = sections.get("summary", [])
    if summary_lines:
        return " ".join(summary_lines)[:600]
    # Fallback concise excerpt
    return " ".join(lines[:6])[:400]


class CandidateExtractor:
    """Extracts structured candidate profile information from resume text."""

    @staticmethod
    def extract(raw_text: str, filename: str) -> dict[str, Any]:
        lines = _preserve_lines(raw_text)
        preserved_text = "\n".join(lines)
        sections = _split_sections(lines)

        contact = _extract_contact(lines, preserved_text)
        candidate_name = _extract_name(lines, contact["email"], filename)
        skills = _extract_skills(sections, preserved_text)
        qualifications = _extract_qualifications(sections, lines)
        experience, experience_years = _extract_experience(sections)
        certifications = _extract_certifications(sections, lines)
        summary = _extract_summary(sections, lines)

        return {
            "candidate_name": candidate_name,
            "email": contact["email"],
            "phone": contact["phone"],
            "linkedin": contact["linkedin"],
            "github": contact["github"],
            "summary": summary,
            "skills": skills,
            "qualifications": qualifications,
            "experience": experience,
            "experience_years": experience_years,
            "certifications": certifications,
            "raw_text": preserved_text,
        }

    @staticmethod
    def extract_job_from_text(raw_text: str, filename: str) -> dict[str, Any]:
        """Extract structured JD fields when a recruiter uploads a JD PDF/DOCX."""
        lines = _preserve_lines(raw_text)
        preserved_text = "\n".join(lines)

        title = Path(filename).stem.replace("_", " ").replace("-", " ").strip()
        for line in lines[:8]:
            m = re.match(r"^(?:job\s+title|title|position|role)\s*[:\-]\s*(.+)$", line, re.I)
            if m:
                title = m.group(1).strip()
                break

        skills = _extract_skills({}, preserved_text)

        min_exp = 0.0
        for m in EXPLICIT_YEARS_RE.finditer(preserved_text):
            val = float(m.group(1))
            if 0 < val <= 25:
                min_exp = val
                break

        qual_parts: list[str] = []
        for line in lines:
            low = line.lower()
            if any(k in low for k in ("bachelor", "master", "b.tech", "b.e", "degree", "phd", "diploma")):
                qual_parts.append(line.strip("•▪●-–—* "))
                if len(qual_parts) >= 2:
                    break

        return {
            "title": title or "Job Opening",
            "description": preserved_text[:4000],
            "required_skills": skills[:15],
            "preferred_skills": skills[15:22],
            "required_qualifications": "; ".join(qual_parts),
            "min_experience_years": min_exp,
            "preferred_certifications": [],
            "cutoff_score": 65.0,
            "source_type": "uploaded",
            "source_filename": filename,
        }
