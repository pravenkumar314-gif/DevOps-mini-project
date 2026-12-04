"""
SQLite Persistence Layer for the Recruitment Screening & Job Matching Platform.

Stores candidates, extracted structured profiles, job descriptions,
screening runs, and application matching history in data/recruitment.db.
"""

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

from backend.utils.logger import logger


DEFAULT_DB_PATH = Path("data/recruitment.db")


class RecruitmentDB:
    """Thread-safe SQLite repository for recruitment entities and history."""

    def __init__(self, db_path: Path | str = DEFAULT_DB_PATH):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    @contextmanager
    def _connect(self):
        conn = sqlite3.connect(str(self.db_path), timeout=30.0)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        try:
            with conn:
                yield conn
        finally:
            conn.close()

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS candidates (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    filename TEXT NOT NULL,
                    file_path TEXT NOT NULL,
                    file_hash TEXT UNIQUE NOT NULL,
                    candidate_name TEXT NOT NULL,
                    email TEXT DEFAULT '',
                    phone TEXT DEFAULT '',
                    linkedin TEXT DEFAULT '',
                    github TEXT DEFAULT '',
                    summary TEXT DEFAULT '',
                    skills_json TEXT NOT NULL,
                    qualifications_json TEXT NOT NULL,
                    experience_json TEXT NOT NULL,
                    experience_years REAL DEFAULT 0.0,
                    certifications_json TEXT NOT NULL,
                    raw_text TEXT NOT NULL,
                    clean_text TEXT NOT NULL,
                    embedding_json TEXT NOT NULL,
                    uploaded_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS job_descriptions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    department TEXT DEFAULT '',
                    location TEXT DEFAULT '',
                    employment_type TEXT DEFAULT 'Full-time',
                    description TEXT NOT NULL,
                    required_skills_json TEXT NOT NULL,
                    preferred_skills_json TEXT NOT NULL,
                    required_qualifications TEXT DEFAULT '',
                    min_experience_years REAL DEFAULT 0.0,
                    preferred_certifications_json TEXT NOT NULL,
                    cutoff_score REAL DEFAULT 65.0,
                    source_type TEXT DEFAULT 'created',
                    source_filename TEXT DEFAULT '',
                    embedding_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS screening_runs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    job_id INTEGER NOT NULL REFERENCES job_descriptions(id) ON DELETE CASCADE,
                    job_title TEXT NOT NULL,
                    cutoff_score REAL NOT NULL,
                    total_candidates INTEGER NOT NULL,
                    shortlisted_count INTEGER NOT NULL,
                    rejected_count INTEGER NOT NULL,
                    average_score REAL NOT NULL,
                    top_score REAL NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS applications (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    run_id INTEGER REFERENCES screening_runs(id) ON DELETE SET NULL,
                    job_id INTEGER NOT NULL REFERENCES job_descriptions(id) ON DELETE CASCADE,
                    candidate_id INTEGER NOT NULL REFERENCES candidates(id) ON DELETE CASCADE,
                    job_title TEXT NOT NULL,
                    candidate_name TEXT NOT NULL,
                    candidate_filename TEXT NOT NULL,
                    suitability_score REAL NOT NULL,
                    skill_score REAL NOT NULL,
                    semantic_score REAL NOT NULL,
                    experience_score REAL NOT NULL,
                    qualification_score REAL NOT NULL,
                    certification_score REAL NOT NULL,
                    rank INTEGER NOT NULL,
                    status TEXT NOT NULL,
                    matched_skills_json TEXT NOT NULL,
                    missing_skills_json TEXT NOT NULL,
                    bonus_skills_json TEXT NOT NULL,
                    recommendation TEXT NOT NULL,
                    ai_review TEXT DEFAULT '',
                    manual_override INTEGER DEFAULT 0,
                    applied_at TEXT NOT NULL
                );
                """
            )
        logger.info("RecruitmentDB initialized at %s", self.db_path)

    @staticmethod
    def _now_iso() -> str:
        return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    @staticmethod
    def _load_json(raw: str | None, default: Any) -> Any:
        if not raw:
            return default
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            return default

    def _row_to_candidate(self, row: sqlite3.Row, include_vectors: bool = False) -> dict[str, Any]:
        item: dict[str, Any] = {
            "id": row["id"],
            "filename": row["filename"],
            "file_path": row["file_path"],
            "file_hash": row["file_hash"],
            "candidate_name": row["candidate_name"],
            "email": row["email"] or "",
            "phone": row["phone"] or "",
            "linkedin": row["linkedin"] or "",
            "github": row["github"] or "",
            "summary": row["summary"] or "",
            "skills": self._load_json(row["skills_json"], []),
            "qualifications": self._load_json(row["qualifications_json"], []),
            "experience": self._load_json(row["experience_json"], []),
            "experience_years": float(row["experience_years"] or 0.0),
            "certifications": self._load_json(row["certifications_json"], []),
            "uploaded_at": row["uploaded_at"],
        }
        if include_vectors:
            item["raw_text"] = row["raw_text"]
            item["clean_text"] = row["clean_text"]
            item["embedding"] = self._load_json(row["embedding_json"], [])
        return item

    def _row_to_job(self, row: sqlite3.Row, include_vectors: bool = False) -> dict[str, Any]:
        item: dict[str, Any] = {
            "id": row["id"],
            "title": row["title"],
            "department": row["department"] or "",
            "location": row["location"] or "",
            "employment_type": row["employment_type"] or "Full-time",
            "description": row["description"],
            "required_skills": self._load_json(row["required_skills_json"], []),
            "preferred_skills": self._load_json(row["preferred_skills_json"], []),
            "required_qualifications": row["required_qualifications"] or "",
            "min_experience_years": float(row["min_experience_years"] or 0.0),
            "preferred_certifications": self._load_json(row["preferred_certifications_json"], []),
            "cutoff_score": float(row["cutoff_score"] or 65.0),
            "source_type": row["source_type"] or "created",
            "source_filename": row["source_filename"] or "",
            "created_at": row["created_at"],
        }
        if include_vectors:
            item["embedding"] = self._load_json(row["embedding_json"], [])
        return item

    def _row_to_application(self, row: sqlite3.Row) -> dict[str, Any]:
        keys = set(row.keys())
        item: dict[str, Any] = {
            "id": row["id"],
            "run_id": row["run_id"],
            "job_id": row["job_id"],
            "candidate_id": row["candidate_id"],
            "job_title": row["job_title"],
            "candidate_name": row["candidate_name"],
            "candidate_filename": row["candidate_filename"],
            "suitability_score": float(row["suitability_score"]),
            "skill_score": float(row["skill_score"]),
            "semantic_score": float(row["semantic_score"]),
            "experience_score": float(row["experience_score"]),
            "qualification_score": float(row["qualification_score"]),
            "certification_score": float(row["certification_score"]),
            "rank": int(row["rank"]),
            "status": row["status"],
            "matched_skills": self._load_json(row["matched_skills_json"], []),
            "missing_skills": self._load_json(row["missing_skills_json"], []),
            "bonus_skills": self._load_json(row["bonus_skills_json"], []),
            "recommendation": row["recommendation"],
            "ai_review": row["ai_review"] or "",
            "manual_override": bool(row["manual_override"]),
            "applied_at": row["applied_at"],
        }
        if "skills_json" in keys:
            item["candidate_skills"] = self._load_json(row["skills_json"], [])
        if "qualifications_json" in keys:
            item["candidate_qualifications"] = self._load_json(row["qualifications_json"], [])
        if "experience_json" in keys:
            item["candidate_experience"] = self._load_json(row["experience_json"], [])
        if "experience_years" in keys:
            item["candidate_experience_years"] = float(row["experience_years"] or 0.0)
        if "certifications_json" in keys:
            item["candidate_certifications"] = self._load_json(row["certifications_json"], [])
        if "email" in keys:
            item["candidate_email"] = row["email"] or ""
        return item

    # ------------------------------------------------------------------
    # Candidates
    # ------------------------------------------------------------------

    def upsert_candidate(self, payload: dict[str, Any]) -> tuple[dict[str, Any], bool]:
        """Insert or update a candidate resume by file_hash. Returns (record, is_new)."""
        now = self._now_iso()
        with self._connect() as conn:
            existing = conn.execute(
                "SELECT id FROM candidates WHERE file_hash = ?",
                (payload["file_hash"],),
            ).fetchone()

            if existing:
                cand_id = existing["id"]
                conn.execute(
                    """
                    UPDATE candidates
                    SET filename = ?, file_path = ?, candidate_name = ?,
                        email = ?, phone = ?, linkedin = ?, github = ?, summary = ?,
                        skills_json = ?, qualifications_json = ?, experience_json = ?,
                        experience_years = ?, certifications_json = ?,
                        raw_text = ?, clean_text = ?, embedding_json = ?, uploaded_at = ?
                    WHERE id = ?
                    """,
                    (
                        payload["filename"],
                        payload["file_path"],
                        payload["candidate_name"],
                        payload.get("email", ""),
                        payload.get("phone", ""),
                        payload.get("linkedin", ""),
                        payload.get("github", ""),
                        payload.get("summary", ""),
                        json.dumps(payload.get("skills", [])),
                        json.dumps(payload.get("qualifications", [])),
                        json.dumps(payload.get("experience", [])),
                        float(payload.get("experience_years", 0.0)),
                        json.dumps(payload.get("certifications", [])),
                        payload["raw_text"],
                        payload["clean_text"],
                        json.dumps(payload.get("embedding", [])),
                        now,
                        cand_id,
                    ),
                )
                row = conn.execute("SELECT * FROM candidates WHERE id = ?", (cand_id,)).fetchone()
                return self._row_to_candidate(row, include_vectors=False), False

            cursor = conn.execute(
                """
                INSERT INTO candidates (
                    filename, file_path, file_hash, candidate_name,
                    email, phone, linkedin, github, summary,
                    skills_json, qualifications_json, experience_json,
                    experience_years, certifications_json,
                    raw_text, clean_text, embedding_json, uploaded_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    payload["filename"],
                    payload["file_path"],
                    payload["file_hash"],
                    payload["candidate_name"],
                    payload.get("email", ""),
                    payload.get("phone", ""),
                    payload.get("linkedin", ""),
                    payload.get("github", ""),
                    payload.get("summary", ""),
                    json.dumps(payload.get("skills", [])),
                    json.dumps(payload.get("qualifications", [])),
                    json.dumps(payload.get("experience", [])),
                    float(payload.get("experience_years", 0.0)),
                    json.dumps(payload.get("certifications", [])),
                    payload["raw_text"],
                    payload["clean_text"],
                    json.dumps(payload.get("embedding", [])),
                    now,
                ),
            )
            row = conn.execute("SELECT * FROM candidates WHERE id = ?", (cursor.lastrowid,)).fetchone()
            return self._row_to_candidate(row, include_vectors=False), True

    def list_candidates(self, include_vectors: bool = False) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM candidates ORDER BY id DESC").fetchall()
            return [self._row_to_candidate(r, include_vectors=include_vectors) for r in rows]

    def get_candidate(self, candidate_id: int, include_vectors: bool = False) -> Optional[dict[str, Any]]:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM candidates WHERE id = ?", (candidate_id,)).fetchone()
            return self._row_to_candidate(row, include_vectors=include_vectors) if row else None

    def get_candidates_by_ids(self, candidate_ids: list[int], include_vectors: bool = False) -> list[dict[str, Any]]:
        if not candidate_ids:
            return []
        placeholders = ",".join("?" for _ in candidate_ids)
        with self._connect() as conn:
            rows = conn.execute(
                f"SELECT * FROM candidates WHERE id IN ({placeholders}) ORDER BY id DESC",
                tuple(candidate_ids),
            ).fetchall()
            return [self._row_to_candidate(r, include_vectors=include_vectors) for r in rows]

    def delete_candidate(self, candidate_id: int) -> bool:
        with self._connect() as conn:
            cursor = conn.execute("DELETE FROM candidates WHERE id = ?", (candidate_id,))
            return cursor.rowcount > 0

    def existing_file_hashes(self) -> set[str]:
        with self._connect() as conn:
            rows = conn.execute("SELECT file_hash FROM candidates").fetchall()
            return {r["file_hash"] for r in rows}

    # ------------------------------------------------------------------
    # Job Descriptions
    # ------------------------------------------------------------------

    def create_job(self, payload: dict[str, Any]) -> dict[str, Any]:
        now = self._now_iso()
        with self._connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO job_descriptions (
                    title, department, location, employment_type, description,
                    required_skills_json, preferred_skills_json,
                    required_qualifications, min_experience_years,
                    preferred_certifications_json, cutoff_score,
                    source_type, source_filename, embedding_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    payload["title"],
                    payload.get("department", ""),
                    payload.get("location", ""),
                    payload.get("employment_type", "Full-time"),
                    payload["description"],
                    json.dumps(payload.get("required_skills", [])),
                    json.dumps(payload.get("preferred_skills", [])),
                    payload.get("required_qualifications", ""),
                    float(payload.get("min_experience_years", 0.0)),
                    json.dumps(payload.get("preferred_certifications", [])),
                    float(payload.get("cutoff_score", 65.0)),
                    payload.get("source_type", "created"),
                    payload.get("source_filename", ""),
                    json.dumps(payload.get("embedding", [])),
                    now,
                ),
            )
            row = conn.execute("SELECT * FROM job_descriptions WHERE id = ?", (cursor.lastrowid,)).fetchone()
            return self._row_to_job(row, include_vectors=False)

    def list_jobs(self, include_vectors: bool = False) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM job_descriptions ORDER BY id DESC").fetchall()
            return [self._row_to_job(r, include_vectors=include_vectors) for r in rows]

    def get_job(self, job_id: int, include_vectors: bool = False) -> Optional[dict[str, Any]]:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM job_descriptions WHERE id = ?", (job_id,)).fetchone()
            return self._row_to_job(row, include_vectors=include_vectors) if row else None

    def delete_job(self, job_id: int) -> bool:
        with self._connect() as conn:
            cursor = conn.execute("DELETE FROM job_descriptions WHERE id = ?", (job_id,))
            return cursor.rowcount > 0

    def existing_job_filenames(self) -> set[str]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT source_filename FROM job_descriptions WHERE source_filename != ''"
            ).fetchall()
            return {r["source_filename"] for r in rows}

    # ------------------------------------------------------------------
    # Screening Runs & Applications History
    # ------------------------------------------------------------------

    def save_screening_run(
        self,
        job: dict[str, Any],
        cutoff_score: float,
        match_results: list[dict[str, Any]],
    ) -> tuple[dict[str, Any], list[dict[str, Any]]]:
        now = self._now_iso()
        total = len(match_results)
        shortlisted = sum(1 for m in match_results if m["status"] == "Shortlisted")
        rejected = total - shortlisted
        avg_score = round(sum(m["suitability_score"] for m in match_results) / total, 1) if total else 0.0
        top_score = max((m["suitability_score"] for m in match_results), default=0.0)

        with self._connect() as conn:
            run_cursor = conn.execute(
                """
                INSERT INTO screening_runs (
                    job_id, job_title, cutoff_score, total_candidates,
                    shortlisted_count, rejected_count, average_score, top_score, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    job["id"],
                    job["title"],
                    float(cutoff_score),
                    total,
                    shortlisted,
                    rejected,
                    avg_score,
                    top_score,
                    now,
                ),
            )
            run_id = run_cursor.lastrowid

            app_ids = []
            for item in match_results:
                app_cursor = conn.execute(
                    """
                    INSERT INTO applications (
                        run_id, job_id, candidate_id, job_title,
                        candidate_name, candidate_filename,
                        suitability_score, skill_score, semantic_score,
                        experience_score, qualification_score, certification_score,
                        rank, status, matched_skills_json, missing_skills_json,
                        bonus_skills_json, recommendation, ai_review, manual_override, applied_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        run_id,
                        job["id"],
                        item["candidate_id"],
                        job["title"],
                        item["candidate_name"],
                        item["candidate_filename"],
                        float(item["suitability_score"]),
                        float(item["skill_score"]),
                        float(item["semantic_score"]),
                        float(item["experience_score"]),
                        float(item["qualification_score"]),
                        float(item["certification_score"]),
                        int(item["rank"]),
                        item["status"],
                        json.dumps(item.get("matched_skills", [])),
                        json.dumps(item.get("missing_skills", [])),
                        json.dumps(item.get("bonus_skills", [])),
                        item["recommendation"],
                        item.get("ai_review", ""),
                        0,
                        now,
                    ),
                )
                app_ids.append(app_cursor.lastrowid)

            run_row = conn.execute("SELECT * FROM screening_runs WHERE id = ?", (run_id,)).fetchone()
            app_rows = self._fetch_applications_with_candidates(conn, where="a.run_id = ?", params=(run_id,))
            return dict(run_row), app_rows

    @staticmethod
    def _fetch_applications_with_candidates(
        conn: sqlite3.Connection,
        where: str = "1=1",
        params: tuple[Any, ...] = (),
        order_by: str = "a.rank ASC, a.suitability_score DESC",
        limit: Optional[int] = None,
    ) -> list[dict[str, Any]]:
        limit_clause = f"LIMIT {int(limit)}" if limit else ""
        query = f"""
            SELECT a.*,
                   c.skills_json, c.qualifications_json, c.experience_json,
                   c.experience_years, c.certifications_json, c.email
            FROM applications a
            JOIN candidates c ON a.candidate_id = c.id
            WHERE {where}
            ORDER BY {order_by}
            {limit_clause}
        """
        rows = conn.execute(query, params).fetchall()
        helper = RecruitmentDB.__new__(RecruitmentDB)
        return [helper._row_to_application(r) for r in rows]

    def list_screening_runs(self, job_id: Optional[int] = None) -> list[dict[str, Any]]:
        with self._connect() as conn:
            if job_id is not None:
                rows = conn.execute(
                    "SELECT * FROM screening_runs WHERE job_id = ? ORDER BY id DESC",
                    (job_id,),
                ).fetchall()
            else:
                rows = conn.execute("SELECT * FROM screening_runs ORDER BY id DESC").fetchall()
            return [dict(r) for r in rows]

    def get_screening_run(self, run_id: int) -> Optional[dict[str, Any]]:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM screening_runs WHERE id = ?", (run_id,)).fetchone()
            return dict(row) if row else None

    def get_latest_run_for_job(self, job_id: Optional[int] = None) -> Optional[dict[str, Any]]:
        with self._connect() as conn:
            if job_id is not None:
                row = conn.execute(
                    "SELECT * FROM screening_runs WHERE job_id = ? ORDER BY id DESC LIMIT 1",
                    (job_id,),
                ).fetchone()
            else:
                row = conn.execute("SELECT * FROM screening_runs ORDER BY id DESC LIMIT 1").fetchone()
            return dict(row) if row else None

    def get_applications_for_run(self, run_id: int) -> list[dict[str, Any]]:
        with self._connect() as conn:
            return self._fetch_applications_with_candidates(conn, where="a.run_id = ?", params=(run_id,))

    def get_application(self, application_id: int) -> Optional[dict[str, Any]]:
        with self._connect() as conn:
            rows = self._fetch_applications_with_candidates(
                conn,
                where="a.id = ?",
                params=(application_id,),
                limit=1,
            )
            return rows[0] if rows else None

    def get_latest_application_per_candidate(self, job_id: Optional[int] = None) -> dict[int, dict[str, Any]]:
        with self._connect() as conn:
            if job_id is not None:
                rows = self._fetch_applications_with_candidates(
                    conn,
                    where="a.job_id = ?",
                    params=(job_id,),
                    order_by="a.id DESC",
                )
            else:
                rows = self._fetch_applications_with_candidates(
                    conn,
                    where="1=1",
                    params=(),
                    order_by="a.id DESC",
                )
        latest: dict[int, dict[str, Any]] = {}
        for app in rows:
            cid = app["candidate_id"]
            if cid not in latest:
                latest[cid] = app
        return latest

    def update_application_status(self, application_id: int, status: str) -> Optional[dict[str, Any]]:
        with self._connect() as conn:
            row = conn.execute("SELECT run_id FROM applications WHERE id = ?", (application_id,)).fetchone()
            if not row:
                return None
            run_id = row["run_id"]
            conn.execute(
                "UPDATE applications SET status = ?, manual_override = 1 WHERE id = ?",
                (status, application_id),
            )
            if run_id is not None:
                counts = conn.execute(
                    """
                    SELECT
                        COUNT(*) AS total,
                        SUM(CASE WHEN status = 'Shortlisted' THEN 1 ELSE 0 END) AS shortlisted
                    FROM applications
                    WHERE run_id = ?
                    """,
                    (run_id,),
                ).fetchone()
                total = counts["total"] or 0
                shortlisted = counts["shortlisted"] or 0
                rejected = total - shortlisted
                conn.execute(
                    """
                    UPDATE screening_runs
                    SET shortlisted_count = ?, rejected_count = ?
                    WHERE id = ?
                    """,
                    (shortlisted, rejected, run_id),
                )
            rows = self._fetch_applications_with_candidates(
                conn,
                where="a.id = ?",
                params=(application_id,),
                limit=1,
            )
            return rows[0] if rows else None

    def save_ai_review(self, application_id: int, ai_review: str) -> Optional[dict[str, Any]]:
        with self._connect() as conn:
            cursor = conn.execute(
                "UPDATE applications SET ai_review = ? WHERE id = ?",
                (ai_review, application_id),
            )
            if cursor.rowcount == 0:
                return None
            rows = self._fetch_applications_with_candidates(
                conn,
                where="a.id = ?",
                params=(application_id,),
                limit=1,
            )
            return rows[0] if rows else None

    def list_history(
        self,
        job_id: Optional[int] = None,
        candidate_id: Optional[int] = None,
        status: Optional[str] = None,
        limit: int = 200,
    ) -> list[dict[str, Any]]:
        clauses = ["1=1"]
        params: list[Any] = []
        if job_id is not None:
            clauses.append("a.job_id = ?")
            params.append(job_id)
        if candidate_id is not None:
            clauses.append("a.candidate_id = ?")
            params.append(candidate_id)
        if status and status in ("Shortlisted", "Rejected"):
            clauses.append("a.status = ?")
            params.append(status)
        where_sql = " AND ".join(clauses)
        with self._connect() as conn:
            return self._fetch_applications_with_candidates(
                conn,
                where=where_sql,
                params=tuple(params),
                order_by="a.id DESC",
                limit=limit,
            )
