"""
Resume-to-Job Matching & Candidate Ranking Engine.

Implements a hybrid multi-factor matching algorithm combining:
  1. Required & Preferred Skill Alignment (45%)
  2. Semantic Similarity via SentenceTransformer Embeddings (30%)
  3. Experience Fit (12%)
  4. Qualifications Alignment (8%)
  5. Certifications Alignment (5%)

Also supports optional on-demand LLM deep recruiter review via LLMService.
"""

import math
import re
from typing import Any

from backend.services.candidate_extractor import normalize_skill_name
from backend.utils.logger import logger


# Related skill families so partial credit can be awarded meaningfully
SKILL_FAMILIES: list[set[str]] = [
    {"sql", "mysql", "postgresql", "sqlite", "oracle", "microsoft sql server", "pl/sql", "dbms"},
    {"aws", "ec2", "s3", "azure", "google cloud", "cloud computing"},
    {"docker", "kubernetes", "ci/cd", "jenkins", "github actions", "terraform"},
    {"pytorch", "tensorflow", "keras", "machine learning", "deep learning", "scikit-learn"},
    {"llm", "rag", "langchain", "langgraph", "generative ai", "prompt engineering", "huggingface", "hugging face"},
    {"react", "angular", "vue.js", "next.js", "javascript", "typescript", "html", "css"},
    {"fastapi", "django", "flask", "node.js", "express.js", "spring boot", "asp.net", ".net"},
    {".net", "c#", "asp.net", "vb.net", "wcf", "mvc", "silverlight"},
    {"data analysis", "data cleaning", "exploratory data analysis", "pandas", "numpy", "statistics", "excel", "power bi", "tableau"},
]


def _cosine_similarity(vec_a: list[float], vec_b: list[float]) -> float:
    if not vec_a or not vec_b or len(vec_a) != len(vec_b):
        return 0.0
    dot = sum(a * b for a, b in zip(vec_a, vec_b))
    norm_a = math.sqrt(sum(a * a for a in vec_a))
    norm_b = math.sqrt(sum(b * b for b in vec_b))
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return max(-1.0, min(1.0, dot / (norm_a * norm_b)))


def _skill_in_text(skill: str, text_lower: str) -> bool:
    escaped = re.escape(skill.lower())
    return bool(re.search(rf"(?<![a-z0-9+#.]){escaped}(?![a-z0-9+#.])", text_lower))


def _related_family_match(req_lower: str, cand_skills_lower: set[str]) -> bool:
    for family in SKILL_FAMILIES:
        if req_lower in family and (cand_skills_lower & family):
            return True
    return False


def _degree_level(text: str) -> int:
    low = text.lower()
    if any(k in low for k in ("phd", "ph.d", "doctorate")):
        return 4
    if any(k in low for k in ("m.tech", "m.e", "m.s", "m.sc", "mca", "mba", "master")):
        return 3
    if any(k in low for k in ("b.tech", "b.e", "b.sc", "bca", "bba", "bachelor")):
        return 2
    if any(k in low for k in ("diploma", "associate")):
        return 1
    return 0


class MatchingService:
    """Hybrid Resume-to-Job Matching, Scoring, and Ranking Engine."""

    WEIGHT_SKILLS = 0.45
    WEIGHT_SEMANTIC = 0.30
    WEIGHT_EXPERIENCE = 0.12
    WEIGHT_QUALIFICATIONS = 0.08
    WEIGHT_CERTIFICATIONS = 0.05

    @classmethod
    def evaluate_candidate(
        cls,
        candidate: dict[str, Any],
        job: dict[str, Any],
        cutoff_score: float | None = None,
    ) -> dict[str, Any]:
        """Compute suitability score, component scores, matched/missing skills, and decision."""
        effective_cutoff = float(cutoff_score if cutoff_score is not None else job.get("cutoff_score", 65.0))
        cand_raw_lower = (candidate.get("raw_text") or "").lower()
        cand_skills = [normalize_skill_name(s) for s in candidate.get("skills", []) if s]
        cand_skills_lower = {s.lower() for s in cand_skills}

        req_skills = [normalize_skill_name(s) for s in job.get("required_skills", []) if s.strip()]
        pref_skills = [normalize_skill_name(s) for s in job.get("preferred_skills", []) if s.strip()]

        # ------------------------------------------------------------------
        # 1. Skill Matching Score
        # ------------------------------------------------------------------
        matched_skills: list[str] = []
        missing_skills: list[str] = []
        partial_credit = 0.0

        if req_skills:
            for req in req_skills:
                req_low = req.lower()
                if req_low in cand_skills_lower or _skill_in_text(req, cand_raw_lower):
                    matched_skills.append(req)
                    partial_credit += 1.0
                elif _related_family_match(req_low, cand_skills_lower):
                    matched_skills.append(f"{req} (Related)")
                    partial_credit += 0.55
                else:
                    missing_skills.append(req)
            base_skill_pct = (partial_credit / len(req_skills)) * 100.0
        else:
            # Fallback when JD has no explicit required skills list
            base_skill_pct = min(100.0, len(cand_skills) * 8.0)

        bonus_skills: list[str] = []
        bonus_points = 0.0
        if pref_skills:
            for pref in pref_skills:
                if pref.lower() in cand_skills_lower or _skill_in_text(pref, cand_raw_lower):
                    bonus_skills.append(pref)
            bonus_points = (len(bonus_skills) / len(pref_skills)) * 10.0

        skill_score = round(min(100.0, base_skill_pct + bonus_points), 1)

        # ------------------------------------------------------------------
        # 2. Semantic Similarity Score
        # ------------------------------------------------------------------
        cos_sim = _cosine_similarity(candidate.get("embedding", []), job.get("embedding", []))
        # Calibrate SentenceTransformer all-MiniLM-L6-v2 cosine range [0.15, 0.72] -> [0, 100]
        semantic_score = round(max(0.0, min(100.0, ((cos_sim - 0.15) / 0.57) * 100.0)), 1)

        # ------------------------------------------------------------------
        # 3. Experience Fit Score
        # ------------------------------------------------------------------
        min_exp = float(job.get("min_experience_years", 0.0) or 0.0)
        cand_exp = float(candidate.get("experience_years", 0.0) or 0.0)
        cand_exp_items = candidate.get("experience", [])

        if min_exp <= 0.0:
            experience_score = round(min(100.0, 75.0 + min(len(cand_exp_items), 5) * 5.0), 1)
        elif cand_exp >= min_exp:
            experience_score = 100.0
        elif cand_exp > 0.0:
            experience_score = round(min(90.0, (cand_exp / min_exp) * 85.0), 1)
        else:
            experience_score = 35.0 if cand_exp_items else 15.0

        # ------------------------------------------------------------------
        # 4. Qualifications Alignment Score
        # ------------------------------------------------------------------
        req_qual = (job.get("required_qualifications") or "").strip()
        cand_quals = candidate.get("qualifications", [])
        cand_qual_text = " ".join(cand_quals)

        if not req_qual:
            qualification_score = 95.0 if cand_quals else 60.0
        else:
            req_level = _degree_level(req_qual)
            cand_level = _degree_level(cand_qual_text)
            level_score = 100.0 if (req_level == 0 or cand_level >= req_level) else max(40.0, cand_level / max(1, req_level) * 85.0)
            req_tokens = {w for w in re.findall(r"[a-z]{3,}", req_qual.lower()) if w not in {"and", "the", "with", "degree", "required", "equivalent"}}
            overlap = sum(1 for t in req_tokens if t in cand_qual_text.lower() or t in cand_raw_lower)
            domain_score = (overlap / len(req_tokens) * 100.0) if req_tokens else 85.0
            qualification_score = round(0.6 * level_score + 0.4 * domain_score, 1)

        # ------------------------------------------------------------------
        # 5. Certifications Fit Score
        # ------------------------------------------------------------------
        pref_certs = [c.strip() for c in job.get("preferred_certifications", []) if c.strip()]
        cand_certs = candidate.get("certifications", [])
        cand_certs_text = " ".join(cand_certs).lower()

        if pref_certs:
            matched_certs = sum(
                1 for c in pref_certs
                if c.lower() in cand_certs_text or c.lower() in cand_raw_lower
            )
            certification_score = round((matched_certs / len(pref_certs)) * 100.0, 1)
        else:
            if len(cand_certs) >= 2:
                certification_score = 100.0
            elif len(cand_certs) == 1:
                certification_score = 80.0
            else:
                certification_score = 55.0

        # ------------------------------------------------------------------
        # Weighted Suitability Score & Decision
        # ------------------------------------------------------------------
        suitability_score = round(
            cls.WEIGHT_SKILLS * skill_score
            + cls.WEIGHT_SEMANTIC * semantic_score
            + cls.WEIGHT_EXPERIENCE * experience_score
            + cls.WEIGHT_QUALIFICATIONS * qualification_score
            + cls.WEIGHT_CERTIFICATIONS * certification_score,
            1,
        )
        suitability_score = max(0.0, min(100.0, suitability_score))
        status = "Shortlisted" if suitability_score >= effective_cutoff else "Rejected"

        recommendation = cls._build_recommendation(
            candidate_name=candidate.get("candidate_name", "Candidate"),
            job_title=job.get("title", "the role"),
            status=status,
            suitability_score=suitability_score,
            cutoff_score=effective_cutoff,
            matched_skills=matched_skills,
            missing_skills=missing_skills,
            cand_exp=cand_exp,
            min_exp=min_exp,
            cand_certs=cand_certs,
        )

        return {
            "candidate_id": candidate["id"],
            "candidate_name": candidate["candidate_name"],
            "candidate_filename": candidate["filename"],
            "suitability_score": suitability_score,
            "skill_score": skill_score,
            "semantic_score": semantic_score,
            "experience_score": experience_score,
            "qualification_score": qualification_score,
            "certification_score": certification_score,
            "status": status,
            "matched_skills": matched_skills,
            "missing_skills": missing_skills,
            "bonus_skills": bonus_skills,
            "recommendation": recommendation,
        }

    @classmethod
    def screen_candidates(
        cls,
        candidates: list[dict[str, Any]],
        job: dict[str, Any],
        cutoff_score: float | None = None,
    ) -> list[dict[str, Any]]:
        """Evaluate and rank all candidates descending by suitability score."""
        results = [cls.evaluate_candidate(cand, job, cutoff_score=cutoff_score) for cand in candidates]
        results.sort(
            key=lambda item: (
                item["suitability_score"],
                item["skill_score"],
                item["semantic_score"],
            ),
            reverse=True,
        )
        for idx, item in enumerate(results, start=1):
            item["rank"] = idx
        return results

    @staticmethod
    def _build_recommendation(
        candidate_name: str,
        job_title: str,
        status: str,
        suitability_score: float,
        cutoff_score: float,
        matched_skills: list[str],
        missing_skills: list[str],
        cand_exp: float,
        min_exp: float,
        cand_certs: list[str],
    ) -> str:
        parts: list[str] = []
        if status == "Shortlisted":
            parts.append(
                f"Recommended for shortlist for {job_title} ({suitability_score}/100, above {cutoff_score:.0f} cutoff)."
            )
        else:
            parts.append(
                f"Not shortlisted for {job_title} ({suitability_score}/100, below {cutoff_score:.0f} cutoff)."
            )

        if matched_skills:
            parts.append(f"Matched skills: {', '.join(matched_skills[:6])}.")
        if missing_skills:
            parts.append(f"Missing required skills: {', '.join(missing_skills[:6])}.")
        if min_exp > 0 and cand_exp < min_exp:
            parts.append(f"Experience ({cand_exp:.1f} yrs) is below requested {min_exp:.1f} yrs.")
        elif cand_exp > 0:
            parts.append(f"Brings {cand_exp:.1f} yrs documented experience.")
        if cand_certs:
            parts.append(f"Holds {len(cand_certs)} certification(s).")

        return " ".join(parts)

    @staticmethod
    def generate_ai_recruiter_review(
        application: dict[str, Any],
        candidate: dict[str, Any],
        job: dict[str, Any],
    ) -> str:
        """Optionally enrich an application with an LLM-authored recruiter brief."""
        from backend.llm.llm_service import LLMService

        prompt = f"""
You are a senior technical recruiter reviewing a candidate for "{job['title']}".

Job Required Skills: {', '.join(job.get('required_skills', []))}
Minimum Experience: {job.get('min_experience_years', 0)} years
Job Description: {job.get('description', '')[:1200]}

Candidate: {candidate.get('candidate_name')}
Extracted Skills: {', '.join(candidate.get('skills', []))}
Qualifications: {'; '.join(candidate.get('qualifications', []))}
Experience ({candidate.get('experience_years', 0)} yrs): {'; '.join(candidate.get('experience', [])[:6])}
Certifications: {'; '.join(candidate.get('certifications', []))}

Automated Match Result:
- Suitability Score: {application['suitability_score']}/100 ({application['status']})
- Matched Skills: {', '.join(application.get('matched_skills', []))}
- Missing Skills: {', '.join(application.get('missing_skills', []))}

Provide a concise, actionable 3-4 sentence recruiter evaluation: key strengths, critical risks/gaps, and suggested interview focus areas.
"""
        try:
            llm = LLMService()
            answer = llm.generate_answer(prompt)
            return (answer or "").strip()
        except Exception as err:
            logger.warning("AI deep review fallback triggered: %s", err)
            return (
                f"{application['recommendation']} "
                "Focus technical screening on missing required skills and hands-on verification of matched projects."
            )
