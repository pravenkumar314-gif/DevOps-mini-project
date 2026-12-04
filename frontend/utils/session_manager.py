import streamlit as st


class SessionManager:
    """Single source of truth for all Streamlit session state in the app.

    Nothing else in the app should read/write st.session_state directly for
    the keys managed here - go through these methods instead.
    """

    @staticmethod
    def initialize():
        defaults = {
            "resume_uploaded": False,
            "resume_name": None,
            "resume_chunks": None,
            "resume_characters": None,
            "resume_failed": False,
            "resume_error": None,
            "jd_uploaded": False,
            "jd_name": None,
            "jd_chunks": None,
            "jd_characters": None,
            "jd_failed": False,
            "jd_error": None,
            "messages": [],
            "pending_question": None,
            "active_nav": "chat",
            "selected_job_id": None,
            "selected_run_id": None,
        }
        for key, value in defaults.items():
            if key not in st.session_state:
                st.session_state[key] = value

    # ---------------- Resume ----------------

    @staticmethod
    def set_resume(filename: str, characters=None, chunks=None):
        st.session_state.resume_uploaded = True
        st.session_state.resume_name = filename
        st.session_state.resume_characters = characters
        st.session_state.resume_chunks = chunks
        st.session_state.resume_failed = False
        st.session_state.resume_error = None

    @staticmethod
    def set_resume_failed(error_message: str):
        st.session_state.resume_failed = True
        st.session_state.resume_error = error_message

    @staticmethod
    def resume_uploaded():
        return bool(st.session_state.get("resume_uploaded", False))

    # ---------------- Job description ----------------

    @staticmethod
    def set_jd(filename: str, characters=None, chunks=None):
        st.session_state.jd_uploaded = True
        st.session_state.jd_name = filename
        st.session_state.jd_characters = characters
        st.session_state.jd_chunks = chunks
        st.session_state.jd_failed = False
        st.session_state.jd_error = None

    @staticmethod
    def set_jd_failed(error_message: str):
        st.session_state.jd_failed = True
        st.session_state.jd_error = error_message

    @staticmethod
    def jd_uploaded():
        return bool(st.session_state.get("jd_uploaded", False))

    # ---------------- Chat ----------------

    @staticmethod
    def queue_question(question: str):
        """Queue a question for processing on the next run.

        Used by both the chat input and the quick-question / popular-question
        buttons so there is exactly one path that talks to the API.
        """
        st.session_state.pending_question = question

    @staticmethod
    def pop_pending_question():
        question = st.session_state.get("pending_question")
        st.session_state.pending_question = None
        return question

    @staticmethod
    def clear_conversation():
        st.session_state.messages = []

    # ---------------- Navigation & Recruiter ----------------

    @staticmethod
    def get_active_nav() -> str:
        return st.session_state.get("active_nav", "chat")

    @staticmethod
    def set_active_nav(page: str):
        st.session_state.active_nav = page

    @staticmethod
    def get_selected_job_id():
        return st.session_state.get("selected_job_id")

    @staticmethod
    def set_selected_job_id(job_id):
        st.session_state.selected_job_id = job_id

    @staticmethod
    def get_selected_run_id():
        return st.session_state.get("selected_run_id")

    @staticmethod
    def set_selected_run_id(run_id):
        st.session_state.selected_run_id = run_id
