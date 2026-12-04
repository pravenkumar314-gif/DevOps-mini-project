import streamlit as st
from frontend.services.api_client import APIClient
from frontend.utils.session_manager import SessionManager


class UploadCard:
    """One glass card for uploading a single document (resume or JD).

    Renders one of four states: empty, uploading, success, failed.
    Talks to the backend only through APIClient.upload_document(), and only
    ever shows fields the API actually returned.
    """

    def __init__(self, icon: str, title: str, document_type: str):
        self.icon = icon
        self.title = title
        self.document_type = document_type
        self.api = APIClient()

    def render(self):
        is_uploaded = (
            SessionManager.resume_uploaded()
            if self.document_type == "resume"
            else SessionManager.jd_uploaded()
        )
        has_failed = st.session_state.get(f"{self.document_type}_failed", False)

        st.markdown(
            f"""
            <div style="font-size:1.8rem">{self.icon}</div>
            <div class="card-title" style="margin-top:8px">{self.title}</div>
            <div class="card-muted">Upload your {self.title.lower()} (PDF or DOCX)</div>
            """,
            unsafe_allow_html=True,
        )

        if is_uploaded:
            self._render_success()
            return

        uploaded_file = st.file_uploader(
            f"Choose {self.title}",
            type=["pdf", "docx"],
            key=f"{self.document_type}_uploader",
            label_visibility="collapsed",
        )

        if has_failed:
            st.markdown(
                f'<div class="file-chip file-chip-error">✕ Upload failed<br>'
                f'<span class="card-muted">{st.session_state.get(f"{self.document_type}_error", "Please try again.")}</span></div>',
                unsafe_allow_html=True,
            )

        if not uploaded_file:
            st.markdown(
                f"""
                <div class="upload-zone">
                    <div class="upload-icon">📥</div>
                    <div class="upload-caption">Drop your {self.title.lower()} here</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            return

        st.markdown(
            f"""
            <div class="file-chip">
                <b>📄 {uploaded_file.name}</b><br>
                <span class="card-muted">{uploaded_file.size / 1024:.1f} KB · Ready to upload</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if st.button(
            f"Upload {self.title}",
            key=f"{self.document_type}_button",
            use_container_width=True,
        ):
            self._upload(uploaded_file)

    def _upload(self, uploaded_file):
        placeholder = st.empty()
        placeholder.markdown(
            '<div class="upload-zone"><div class="upload-caption">Uploading and processing...</div></div>',
            unsafe_allow_html=True,
        )

        result = self.api.upload_document(uploaded_file, self.document_type)
        placeholder.empty()

        if result.get("success") is False:
            message = result.get("message", "Upload failed.")
            if self.document_type == "resume":
                SessionManager.set_resume_failed(message)
            else:
                SessionManager.set_jd_failed(message)
            st.rerun()
            return

        filename = result.get("filename", uploaded_file.name)
        characters = result.get("characters")
        chunks = result.get("total_chunks")

        if self.document_type == "resume":
            SessionManager.set_resume(filename, characters=characters, chunks=chunks)
        else:
            SessionManager.set_jd(filename, characters=characters, chunks=chunks)

        st.rerun()

    def _render_success(self):
        if self.document_type == "resume":
            filename = st.session_state.get("resume_name")
            characters = st.session_state.get("resume_characters")
            chunks = st.session_state.get("resume_chunks")
        else:
            filename = st.session_state.get("jd_name")
            characters = st.session_state.get("jd_characters")
            chunks = st.session_state.get("jd_chunks")

        meta_bits = []
        if characters is not None:
            meta_bits.append(f"{characters:,} characters")
        if chunks is not None:
            meta_bits.append(f"{chunks} chunks")
        meta_line = " · ".join(meta_bits)

        st.markdown(
            f"""
            <div class="file-chip file-chip-success">
                ✓ <b>{filename}</b><br>
                <span class="card-muted">{self.title} ready{" · " + meta_line if meta_line else ""}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
