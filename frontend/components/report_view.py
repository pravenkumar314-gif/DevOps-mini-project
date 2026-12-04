"""
Interactive Project Report Viewer & Anna University 20-Page PDF Builder UI.

Renders inside the Recruiter Platform section of 3PigeonAI using the exact
Obsidian & Amber visual theme while allowing the user to customize remaining
cover fields ("others i will fill afterwards"), preview the interactive HTML
report, upload/inspect output screenshots, and download the 20-page PDF.
"""

from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components

from backend.services.report_generator import (
    DEFAULT_DOCX_PATH,
    DEFAULT_HTML_PATH,
    DEFAULT_PDF_PATH,
    DEFAULT_SCREENSHOT_DIR,
    ReportMetadata,
    build_report_html,
    generate_project_report,
)
from frontend.components.recruiter_views import _render_hero


class ReportView:
    """Interactive Project Report preview, cover editor, and 20-page PDF downloader."""

    @staticmethod
    def render() -> None:
        _render_hero(
            "Report. Preview.",
            "Export.",
            "Interactive 20-page Anna University format project report with live customization and PDF export",
        )

        defaults = ReportMetadata()

        with st.container(border=True):
            st.markdown('<div class="section-label">Anna University Report Details</div>', unsafe_allow_html=True)
            with st.form("report_meta_form"):
                c1, c2 = st.columns(2, gap="medium")
                with c1:
                    course = st.text_input("Course Code & Subject Title", value=defaults.course_code_title)
                    semester = st.text_input("Semester / Academic Year", value=defaults.semester_year)
                    github_url = st.text_input("GitHub Repository Link", value=defaults.github_url)
                with c2:
                    guide = st.text_input("Faculty Guide Name & Designation", value=defaults.faculty_guide)
                    hod = st.text_input("Head of Department", value=defaults.hod_name)
                    sub_date = st.text_input("Submission Month & Year", value=defaults.submission_month_year)

                submit_btn = st.form_submit_button("🔄 Generate / Refresh 20-Page PDF & Interactive Report", use_container_width=True)

            if submit_btn:
                meta = ReportMetadata(
                    github_url=github_url.strip() or defaults.github_url,
                    course_code_title=course.strip() or defaults.course_code_title,
                    semester_year=semester.strip() or defaults.semester_year,
                    faculty_guide=guide.strip() or defaults.faculty_guide,
                    hod_name=hod.strip() or defaults.hod_name,
                    submission_month_year=sub_date.strip() or defaults.submission_month_year,
                )
                with st.spinner("Generating 20-page Anna University PDF & Interactive HTML report..."):
                    out = generate_project_report(meta=meta)
                st.success(
                    f"Generated {out['page_count']}-page Anna University PDF at `{out['pdf_path']}` "
                    f"and interactive HTML at `{out['html_path']}`."
                )

            # Ensure initial report files exist for immediate preview/download
            if not DEFAULT_HTML_PATH.exists() or not DEFAULT_PDF_PATH.exists() or not DEFAULT_DOCX_PATH.exists():
                generate_project_report(meta=defaults)

            d1, d2, d3 = st.columns(3, gap="medium")
            with d1:
                if DEFAULT_PDF_PATH.exists():
                    st.download_button(
                        "⬇ Download 20-Page PDF",
                        data=DEFAULT_PDF_PATH.read_bytes(),
                        file_name="3PigeonAI_Anna_University_Project_Report.pdf",
                        mime="application/pdf",
                        use_container_width=True,
                    )
            with d2:
                if DEFAULT_DOCX_PATH.exists():
                    st.download_button(
                        "⬇ Download Editable DOCX",
                        data=DEFAULT_DOCX_PATH.read_bytes(),
                        file_name="3PigeonAI_Anna_University_Project_Report.docx",
                        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                        use_container_width=True,
                    )
            with d3:
                if DEFAULT_HTML_PATH.exists():
                    st.download_button(
                        "⬇ Download Interactive HTML",
                        data=DEFAULT_HTML_PATH.read_bytes(),
                        file_name="3PigeonAI_Project_Report_Interactive.html",
                        mime="text/html",
                        use_container_width=True,
                    )

        with st.container(border=True):
            st.markdown('<div class="section-label">Interactive 20-Page Report Preview</div>', unsafe_allow_html=True)
            html_preview, _ = build_report_html(meta=defaults, screenshot_dir=DEFAULT_SCREENSHOT_DIR)
            if DEFAULT_HTML_PATH.exists():
                html_preview = DEFAULT_HTML_PATH.read_text(encoding="utf-8")
            components.html(html_preview, height=820, scrolling=True)
