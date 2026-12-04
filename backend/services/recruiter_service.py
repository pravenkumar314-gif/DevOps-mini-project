"""
Recruiter Platform Orchestration Service.

Coordinates:
- Multi-PDF candidate resume uploads and structured extraction
- Workspace upload syncing (without altering existing single-resume RAG flows)
- Job Description creation (structured form + PDF upload)
- Resume-to-job screening & ranking runs
- Skill-based candidate search & filtering
- Shortlisted/Rejected dashboard & application history
"""

import hashlib
import re
import shutil
from pathlib import Path
from typing import Any, Optional

from backend.embeddings.embedding_service import EmbeddingService
from backend.parsers.parser_factory import ParserFactory
from backend.parsers.text_cleaner import TextCleaner
from backend.services.candidate_extractor import CandidateExtractor, normalize_skill_name
from backend.services.matching_service import MatchingService
from backend.services.recruitment_db import RecruitmentDB
from backend.utils.logger import logger


CANDIDATE_UPLOAD_DIR = Path("data/uploads/candidates")
JD_POOL_UPLOAD_DIR = Path("data/uploads/jd_pool")
EXISTING_RESUME_DIR = Path("data/uploads/resume")
EXISTING_JD_DIR = Path("data/uploads/jd")


class RecruiterService:
    """Facade coordinating recruitment persistence, extraction, embeddings, and matching."""

    def __init__(self, db: Optional[RecruitmentDB] = None):
        self.db = db or RecruitmentDB()
        self._embedding_service: Optional[EmbeddingService] = None

    @property
    def embedding_service(self) -> EmbeddingService:
        if self._embedding_service is None:
            self._embedding_service = EmbeddingService()
        return self._embedding_service

    # ------------------------------------------------------------------
    # Candidate PDF Upload & Extraction
    # ------------------------------------------------------------------

    def process_candidate_file(
        self,
        file_bytes: bytes,
        filename: str,
        allow_docx: bool = False,
    ) -> tuple[dict[str, Any], bool]:
        """Save, parse, extract structured info, embed, and persist a candidate resume."""
        ext = Path(filename).suffix.lower()
        allowed = {".pdf", ".docx"} if allow_docx else {".pdf"}
        if ext not in allowed:
            raise ValueError(
                f"Unsupported resume format '{ext}' for '{filename}'. "
                f"Allowed: {', '.join(sorted(allowed)).upper()}"
            )

        CANDIDATE_UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        file_hash = hashlib.sha256(file_bytes).hexdigest()
        safe_name = Path(filename).name
        target_path = CANDIDATE_UPLOAD_DIR / f"{file_hash[:10]}_{safe_name}"
        target_path.write_bytes(file_bytes)

        return self._ingest_resume_path(target_path, safe_name, file_hash)

    def _ingest_resume_path(
        self,
        file_path: Path,
        display_filename: str,
        file_hash: Optional[str] = None,
    ) -> tuple[dict[str, Any], bool]:
        if file_hash is None:
            file_hash = hashlib.sha256(file_path.read_bytes()).hexdigest()

        parser = ParserFactory.get_parser(str(file_path))
        raw_text = parser.extract_text(str(file_path))
        if not raw_text or not raw_text.strip():
            raise ValueError(f"No readable text could be extracted from '{display_filename}'.")

        clean_text = TextCleaner.clean(raw_text)
        extracted = CandidateExtractor.extract(raw_text, display_filename)

        # Build concise semantic summary text for stronger full-resume embedding
        semantic_text = (
            f"Candidate: {extracted['candidate_name']}. "
            f"Skills: {', '.join(extracted['skills'])}. "
            f"Qualifications: {'; '.join(extracted['qualifications'])}. "
            f"Certifications: {'; '.join(extracted['certifications'])}. "
            f"Profile: {clean_text[:3000]}"
        )
        embedding = self.embedding_service.generate_query_embedding(semantic_text)

        record, is_new = self.db.upsert_candidate(
            {
                "filename": display_filename,
                "file_path": str(file_path),
                "file_hash": file_hash,
                "candidate_name": extracted["candidate_name"],
                "email": extracted["email"],
                "phone": extracted["phone"],
                "linkedin": extracted["linkedin"],
                "github": extracted["github"],
                "summary": extracted["summary"],
                "skills": extracted["skills"],
                "qualifications": extracted["qualifications"],
                "experience": extracted["experience"],
                "experience_years": extracted["experience_years"],
                "certifications": extracted["certifications"],
                "raw_text": extracted["raw_text"],
                "clean_text": clean_text,
                "embedding": embedding,
            }
        )
        logger.info("Ingested candidate '%s' (%s) [new=%s]", record["candidate_name"], display_filename, is_new)
        return record, is_new

    def upload_candidates(
        self,
        uploads: list[tuple[str, bytes]],
        job_id: Optional[int] = None,
    ) -> dict[str, Any]:
        """Process one or multiple candidate PDF resumes, optionally applying to a job."""
        processed: list[dict[str, Any]] = []
        errors: list[dict[str, str]] = []
        uploaded_ids: list[int] = []

        for filename, content in uploads:
            try:
                record, is_new = self.process_candidate_file(content, filename, allow_docx=False)
                record["is_new"] = is_new
                processed.append(record)
                uploaded_ids.append(record["id"])
            except Exception as err:
                logger.warning("Failed processing candidate '%s': %s", filename, err)
                errors.append({"filename": filename, "error": str(err)})

        application_results: list[dict[str, Any]] = []
        if job_id is not None and uploaded_ids:
            screened = self.screen_job(job_id=job_id, candidate_ids=uploaded_ids)
            application_results = screened.get("applications", [])

        return {
            "uploaded_count": len(processed),
            "error_count": len(errors),
            "candidates": processed,
            "errors": errors,
            "applications": application_results,
        }

    def sync_existing_workspace_uploads(self) -> dict[str, Any]:
        """Import existing resumes & JDs from data/uploads/{resume,jd} without altering old collections."""
        imported_candidates = 0
        skipped_candidates = 0
        imported_jobs = 0
        skipped_jobs = 0
        errors: list[str] = []

        existing_hashes = self.db.existing_file_hashes()
        if EXISTING_RESUME_DIR.exists():
            for path in sorted(EXISTING_RESUME_DIR.iterdir()):
                if not path.is_file() or path.suffix.lower() not in {".pdf", ".docx"}:
                    continue
                try:
                    fhash = hashlib.sha256(path.read_bytes()).hexdigest()
                    if fhash in existing_hashes:
                        skipped_candidates += 1
                        continue
                    _, is_new = self._ingest_resume_path(path, path.name, fhash)
                    if is_new:
                        imported_candidates += 1
                        existing_hashes.add(fhash)
                    else:
                        skipped_candidates += 1
                except Exception as err:
                    errors.append(f"Resume {path.name}: {err}")

        existing_jd_names = self.db.existing_job_filenames()
        if EXISTING_JD_DIR.exists():
            for path in sorted(EXISTING_JD_DIR.iterdir()):
                if not path.is_file() or path.suffix.lower() not in {".pdf", ".docx"}:
                    continue
                if path.name in existing_jd_names:
                    skipped_jobs += 1
                    continue
                try:
                    self.create_job_from_file(path.read_bytes(), path.name, save_copy=False)
                    imported_jobs += 1
                    existing_jd_names.add(path.name)
                except Exception as err:
                    errors.append(f"JD {path.name}: {err}")

        return {
            "imported_candidates": imported_candidates,
            "skipped_candidates": skipped_candidates,
            "imported_jobs": imported_jobs,
            "skipped_jobs": skipped_jobs,
            "errors": errors,
        }

    # ------------------------------------------------------------------
    # Candidate Listing & Skill-Based Search
    # ------------------------------------------------------------------

    def search_candidates(
        self,
        skills: Optional[list[str]] = None,
        match_mode: str = "all",
        query: str = "",
        min_experience: float = 0.0,
        job_id: Optional[int] = None,
        status: Optional[str] = None,
        min_score: Optional[float] = None,
    ) -> dict[str, Any]:
        """Search and filter candidates by skills, text query, experience, status, and score."""
        all_candidates = self.db.list_candidates(include_vectors=bool(query.strip()))
        latest_apps = self.db.get_latest_application_per_candidate(job_id=job_id)

        # Build complete skill vocabulary across all candidates for filter chips
        skill_counts: dict[str, int] = {}
        for cand in all_candidates:
            for sk in cand.get("skills", []):
                norm = normalize_skill_name(sk)
                if norm:
                    skill_counts[norm] = skill_counts.get(norm, 0) + 1
        available_skills = sorted(skill_counts.keys(), key=lambda s: (-skill_counts[s], s.lower()))

        filter_skills = [normalize_skill_name(s).lower() for s in (skills or []) if s.strip()]
        q_lower = query.strip().lower()
        mode = "any" if match_mode.lower() == "any" else "all"

        filtered: list[dict[str, Any]] = []
        for cand in all_candidates:
            app = latest_apps.get(cand["id"])
            if app:
                cand["latest_score"] = app["suitability_score"]
                cand["latest_status"] = app["status"]
                cand["latest_job_title"] = app["job_title"]
            else:
                cand["latest_score"] = None
                cand["latest_status"] = None
                cand["latest_job_title"] = None

            if float(cand.get("experience_years", 0.0)) < float(min_experience or 0.0):
                continue

            if filter_skills:
                cand_skills_lower = {normalize_skill_name(s).lower() for s in cand.get("skills", [])}
                if mode == "all":
                    if not all(
                        any(self._skill_matches(req, cs) for cs in cand_skills_lower)
                        for req in filter_skills
                    ):
                        continue
                else:
                    if not any(
                        any(self._skill_matches(req, cs) for cs in cand_skills_lower)
                        for req in filter_skills
                    ):
                        continue

            if q_lower:
                haystack = " ".join(
                    [
                        cand.get("candidate_name", ""),
                        cand.get("filename", ""),
                        cand.get("email", ""),
                        cand.get("summary", ""),
                        " ".join(cand.get("skills", [])),
                        " ".join(cand.get("qualifications", [])),
                        " ".join(cand.get("experience", [])),
                        " ".join(cand.get("certifications", [])),
                        cand.get("clean_text", ""),
                    ]
                ).lower()
                if q_lower not in haystack:
                    continue

            if status and status in ("Shortlisted", "Rejected"):
                if cand.get("latest_status") != status:
                    continue

            if min_score is not None and float(min_score) > 0:
                if cand.get("latest_score") is None or float(cand["latest_score"]) < float(min_score):
                    continue

            cand.pop("raw_text", None)
            cand.pop("clean_text", None)
            cand.pop("embedding", None)
            filtered.append(cand)

        return {
            "total_pool": len(all_candidates),
            "filtered_count": len(filtered),
            "available_skills": available_skills,
            "candidates": filtered,
        }

    @staticmethod
    def _skill_matches(req_lower: str, cand_skill_lower: str) -> bool:
        if req_lower == cand_skill_lower:
            return True
        if len(req_lower) >= 3 and len(cand_skill_lower) >= 3:
            p1 = rf"(?<![a-z0-9+#.]){re.escape(req_lower)}(?![a-z0-9+#.])"
            p2 = rf"(?<![a-z0-9+#.]){re.escape(cand_skill_lower)}(?![a-z0-9+#.])"
            return bool(re.search(p1, cand_skill_lower) or re.search(p2, req_lower))
        return False

    # ------------------------------------------------------------------
    # Job Descriptions
    # ------------------------------------------------------------------

    def create_job(self, payload: dict[str, Any]) -> dict[str, Any]:
        req_skills = [normalize_skill_name(s) for s in payload.get("required_skills", []) if s.strip()]
        pref_skills = [normalize_skill_name(s) for s in payload.get("preferred_skills", []) if s.strip()]
        pref_certs = [c.strip() for c in payload.get("preferred_certifications", []) if c.strip()]

        # Deduplicate preserving order
        req_skills = list(dict.fromkeys(req_skills))
        pref_skills = list(dict.fromkeys(pref_skills))

        jd_semantic_text = (
            f"Job Title: {payload['title']}. "
            f"Required Skills: {', '.join(req_skills)}. "
            f"Preferred Skills: {', '.join(pref_skills)}. "
            f"Qualifications: {payload.get('required_qualifications', '')}. "
            f"Description: {payload['description'][:3000]}"
        )
        embedding = self.embedding_service.generate_query_embedding(jd_semantic_text)

        return self.db.create_job(
            {
                **payload,
                "required_skills": req_skills,
                "preferred_skills": pref_skills,
                "preferred_certifications": pref_certs,
                "embedding": embedding,
            }
        )

    def create_job_from_file(
        self,
        file_bytes: bytes,
        filename: str,
        save_copy: bool = True,
        cutoff_score: float = 65.0,
    ) -> dict[str, Any]:
        ext = Path(filename).suffix.lower()
        if ext not in {".pdf", ".docx"}:
            raise ValueError(f"Unsupported JD format '{ext}'. Upload a PDF or DOCX file.")

        JD_POOL_UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        safe_name = Path(filename).name
        target_path = JD_POOL_UPLOAD_DIR / safe_name
        if save_copy or not target_path.exists():
            target_path.write_bytes(file_bytes)

        parser = ParserFactory.get_parser(str(target_path))
        raw_text = parser.extract_text(str(target_path))
        if not raw_text or not raw_text.strip():
            raise ValueError(f"Could not extract text from JD '{filename}'.")

        extracted = CandidateExtractor.extract_job_from_text(raw_text, safe_name)
        extracted["cutoff_score"] = cutoff_score
        return self.create_job(extracted)

    # ------------------------------------------------------------------
    # Screening, Matching & Dashboard
    # ------------------------------------------------------------------

    def screen_job(
        self,
        job_id: int,
        candidate_ids: Optional[list[int]] = None,
        cutoff_score: Optional[float] = None,
    ) -> dict[str, Any]:
        job = self.db.get_job(job_id, include_vectors=True)
        if not job:
            raise ValueError(f"Job Description #{job_id} was not found.")

        if candidate_ids:
            candidates = self.db.get_candidates_by_ids(candidate_ids, include_vectors=True)
        else:
            candidates = self.db.list_candidates(include_vectors=True)

        if not candidates:
            raise ValueError("No candidate resumes available to screen. Upload PDF resumes first.")

        effective_cutoff = float(cutoff_score if cutoff_score is not None else job.get("cutoff_score", 65.0))
        match_results = MatchingService.screen_candidates(candidates, job, cutoff_score=effective_cutoff)
        run_summary, applications = self.db.save_screening_run(job, effective_cutoff, match_results)

        return {
            "run": run_summary,
            "job": self.db.get_job(job_id, include_vectors=False),
            "applications": applications,
        }

    def get_dashboard(
        self,
        job_id: Optional[int] = None,
        run_id: Optional[int] = None,
    ) -> dict[str, Any]:
        run = self.db.get_screening_run(run_id) if run_id is not None else self.db.get_latest_run_for_job(job_id)
        if not run:
            return {
                "run": None,
                "job": self.db.get_job(job_id, include_vectors=False) if job_id else None,
                "summary": {
                    "total_candidates": 0,
                    "shortlisted_count": 0,
                    "rejected_count": 0,
                    "average_score": 0.0,
                    "top_score": 0.0,
                },
                "shortlisted": [],
                "rejected": [],
                "all_ranked": [],
            }

        applications = self.db.get_applications_for_run(run["id"])
        shortlisted = [a for a in applications if a["status"] == "Shortlisted"]
        rejected = [a for a in applications if a["status"] == "Rejected"]
        job = self.db.get_job(run["job_id"], include_vectors=False)

        return {
            "run": run,
            "job": job,
            "summary": {
                "total_candidates": len(applications),
                "shortlisted_count": len(shortlisted),
                "rejected_count": len(rejected),
                "average_score": run["average_score"],
                "top_score": run["top_score"],
            },
            "shortlisted": shortlisted,
            "rejected": rejected,
            "all_ranked": applications,
        }

    def update_application_status(self, application_id: int, status: str) -> dict[str, Any]:
        updated = self.db.update_application_status(application_id, status)
        if not updated:
            raise ValueError(f"Application #{application_id} not found.")
        return updated

    def generate_ai_review(self, application_id: int) -> dict[str, Any]:
        application = self.db.get_application(application_id)
        if not application:
            raise ValueError(f"Application #{application_id} not found.")
        candidate = self.db.get_candidate(application["candidate_id"], include_vectors=False)
        job = self.db.get_job(application["job_id"], include_vectors=False)
        if not candidate or not job:
            raise ValueError("Associated candidate or job record no longer exists.")

        review = MatchingService.generate_ai_recruiter_review(application, candidate, job)
        updated = self.db.save_ai_review(application_id, review)
        return updated or application

    def get_history(
        self,
        job_id: Optional[int] = None,
        candidate_id: Optional[int] = None,
        status: Optional[str] = None,
        limit: int = 200,
    ) -> dict[str, Any]:
        runs = self.db.list_screening_runs(job_id=job_id)
        applications = self.db.list_history(
            job_id=job_id,
            candidate_id=candidate_id,
            status=status,
            limit=limit,
        )
        return {
            "runs": runs,
            "applications": applications,
        }
