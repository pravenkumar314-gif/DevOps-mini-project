"""
Frontend API Client
"""
import os
from urllib.parse import urlparse
import requests

class APIClient:
    def __init__(self,base_url: str | None = None):
            self.base_url = (base_url or os.getenv(
                    "BACKEND_URL",
                    "http://127.0.0.1:8000"
                )
            ).rstrip("/")
            self.upload_timeout = 120
            self.query_timeout = 120
            self.health_timeout = 5
            self._session = requests.Session()
            host = (urlparse(self.base_url).hostname or "").lower()
            if host in {"127.0.0.1", "localhost", "::1"}:
                self._session.trust_env = False


    def upload_document(self, uploaded_file, document_type: str) -> dict:
        files = {
            "file": (
                uploaded_file.name,
                uploaded_file.getvalue(),
                uploaded_file.type,
            )
        }

        try:
            response = self._session.post(
                f"{self.base_url}/documents/upload",
                params={"type": document_type},
                files=files,
                timeout=self.upload_timeout,
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.ConnectionError:
            return {"success": False, "message": "Cannot connect to the backend."}
        except requests.exceptions.Timeout:
            return {"success": False, "message": "Document upload timed out."}
        except requests.exceptions.HTTPError as error:
            return {"success": False, "message": self._http_error_message(error)}
        except requests.exceptions.RequestException as error:
            return {"success": False, "message": f"Request failed: {error}"}

    def ask_question(self, question: str) -> dict:
        try:
            response = self._session.post(
                f"{self.base_url}/rag/query",
                json={"question": question},
                timeout=self.query_timeout,
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.ConnectionError:
            return {"success": False, "message": "Backend is offline."}
        except requests.exceptions.Timeout:
            return {"success": False, "message": "AI request timed out."}
        except requests.exceptions.HTTPError as error:
            return {"success": False, "message": self._http_error_message(error)}
        except requests.exceptions.RequestException as error:
            return {"success": False, "message": f"Request failed: {error}"}

    def health(self) -> dict:
        try:
            response = self._session.get(
                f"{self.base_url}/health",
                timeout=self.health_timeout,
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException:
            return {"status": "offline"}

    @staticmethod
    def _http_error_message(error) -> str:
        response = getattr(error, "response", None)
        if response is None:
            return "Backend request failed."

        try:
            data = response.json()
            if isinstance(data, dict):
                if "detail" in data:
                    return str(data["detail"])
                if "message" in data:
                    return str(data["message"])
        except Exception:
            pass

        return f"Backend returned HTTP {response.status_code}."

    # ---------------- Recruiter Platform API ----------------

    def _request(self, method: str, path: str, timeout: int | None = None, **kwargs) -> dict:
        try:
            response = self._session.request(
                method,
                f"{self.base_url}{path}",
                timeout=timeout or self.query_timeout,
                **kwargs,
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.ConnectionError:
            return {"success": False, "message": "Cannot connect to the backend."}
        except requests.exceptions.Timeout:
            return {"success": False, "message": "Request timed out."}
        except requests.exceptions.HTTPError as error:
            return {"success": False, "message": self._http_error_message(error)}
        except requests.exceptions.RequestException as error:
            return {"success": False, "message": f"Request failed: {error}"}

    def upload_candidate_resumes(self, uploaded_files: list, job_id: int | None = None) -> dict:
        files = [
            ("files", (f.name, f.getvalue(), f.type or "application/pdf"))
            for f in uploaded_files
        ]
        params = {"job_id": job_id} if job_id is not None else None
        return self._request(
            "POST",
            "/recruiter/candidates/upload",
            timeout=self.upload_timeout,
            params=params,
            files=files,
        )

    def sync_existing_uploads(self) -> dict:
        return self._request("POST", "/recruiter/candidates/sync-existing", timeout=self.upload_timeout)

    def list_candidates(
        self,
        skills: list[str] | None = None,
        match_mode: str = "all",
        query: str = "",
        min_experience: float = 0.0,
        job_id: int | None = None,
        status: str = "All",
        min_score: float | None = None,
    ) -> dict:
        params: dict = {
            "skills": ",".join(skills or []),
            "match_mode": match_mode,
            "q": query,
            "min_experience": min_experience,
            "status": status,
        }
        if job_id is not None:
            params["job_id"] = job_id
        if min_score is not None and min_score > 0:
            params["min_score"] = min_score
        return self._request("GET", "/recruiter/candidates", params=params)

    def delete_candidate(self, candidate_id: int) -> dict:
        return self._request("DELETE", f"/recruiter/candidates/{candidate_id}")

    def create_job(self, payload: dict) -> dict:
        return self._request("POST", "/recruiter/jobs", json=payload)

    def upload_job_pdf(self, uploaded_file, cutoff_score: float = 65.0) -> dict:
        files = {
            "file": (
                uploaded_file.name,
                uploaded_file.getvalue(),
                uploaded_file.type or "application/pdf",
            )
        }
        return self._request(
            "POST",
            "/recruiter/jobs/upload",
            timeout=self.upload_timeout,
            params={"cutoff_score": cutoff_score},
            files=files,
        )

    def list_jobs(self) -> dict:
        return self._request("GET", "/recruiter/jobs")

    def delete_job(self, job_id: int) -> dict:
        return self._request("DELETE", f"/recruiter/jobs/{job_id}")

    def screen_job(
        self,
        job_id: int,
        candidate_ids: list[int] | None = None,
        cutoff_score: float | None = None,
    ) -> dict:
        payload: dict = {}
        if candidate_ids is not None:
            payload["candidate_ids"] = candidate_ids
        if cutoff_score is not None:
            payload["cutoff_score"] = cutoff_score
        return self._request("POST", f"/recruiter/jobs/{job_id}/screen", json=payload)

    def get_dashboard(self, job_id: int | None = None, run_id: int | None = None) -> dict:
        params: dict = {}
        if job_id is not None:
            params["job_id"] = job_id
        if run_id is not None:
            params["run_id"] = run_id
        return self._request("GET", "/recruiter/dashboard", params=params)

    def update_application_status(self, application_id: int, status: str) -> dict:
        return self._request(
            "PATCH",
            f"/recruiter/applications/{application_id}/status",
            json={"status": status},
        )

    def generate_ai_review(self, application_id: int) -> dict:
        return self._request("POST", f"/recruiter/applications/{application_id}/ai-review")

    def get_history(
        self,
        job_id: int | None = None,
        candidate_id: int | None = None,
        status: str | None = None,
    ) -> dict:
        params: dict = {}
        if job_id is not None:
            params["job_id"] = job_id
        if candidate_id is not None:
            params["candidate_id"] = candidate_id
        if status and status in ("Shortlisted", "Rejected"):
            params["status"] = status
        return self._request("GET", "/recruiter/history", params=params)
