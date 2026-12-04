import re

import streamlit as st

from frontend.services.api_client import APIClient
from frontend.utils.session_manager import SessionManager
from frontend.components.quick_questions import PRIMARY_QUESTIONS

# Matches an "NN/100" style score the backend already put in its answer text.
# We only ever display a number that came back from the API - never compute one.
_ATS_SCORE_PATTERN = re.compile(r"(\d{1,3})\s*/\s*100")


class ChatBox:
    """The single AI Recruiter workspace: quick-analysis cards, the pigeon/
    nest stage, and the chat itself."""

    def __init__(self):
        self.api = APIClient()

    def render(self):
        self._render_quick_cards()

        st.markdown('<div class="section-label">✨ Ask 3Pigeon</div>', unsafe_allow_html=True)
        st.caption("Understand your resume. Match it against the opportunity. Prepare with confidence.")

        # Nest stage is now rendered separately in app.py
        # self._render_nest_stage()

        for index, message in enumerate(st.session_state.messages):
            self._render_message(message, index)

        question = st.chat_input("Ask anything about your resume or target job...")
        if question:
            self._submit(question, requires_jd=False)

    # ---------------- Sections ----------------

    def _render_quick_cards(self):
        st.markdown('<div class="section-label">Quick Analysis</div>', unsafe_allow_html=True)

        cols = st.columns(6, gap="medium")
        for index, item in enumerate(PRIMARY_QUESTIONS):
            with cols[index]:
                loading_key = f"quick_loading_{item['title']}"
                is_loading = st.session_state.get(loading_key, False)

                card_class = "quick-action-3d"
                if is_loading:
                    card_class += " loading"

                st.markdown(
                    f'<div class="{card_class}"><div class="quick-action-icon">{item["icon"]}</div>'
                    f'<div class="quick-action-title">{item["title"]}</div>'
                    f'<div class="quick-action-desc">{"Analyzing..." if is_loading else "Click for instant analysis"}</div></div>',
                    unsafe_allow_html=True,
                )
                btn_label = "⏳ Analyzing..." if is_loading else "Ask"
                if st.button(btn_label, key=f"quick_{item['title']}", use_container_width=True, disabled=is_loading):
                    self._submit(item["question"], requires_jd=item["requires_jd"], loading_key=loading_key)

    # ---------------- Submission ----------------

    def _submit(self, question: str, requires_jd: bool, loading_key: str = None):
        """Validate document requirements, then queue the question and rerun.

        Queuing (rather than calling the API inline) means it doesn't matter
        which column/card the button lives in - the actual API call always
        happens from the nest stage on the next run.

        loading_key is only set to True right here, immediately before we
        actually queue the question - never before the guard checks. That
        way a card can never get stuck on "Analyzing..." if the guard fails
        (e.g. JD missing), since nothing set the flag in the first place.
        """
        if not SessionManager.resume_uploaded():
            st.warning("Upload your resume first to start the conversation.")
            return

        if requires_jd and not SessionManager.jd_uploaded():
            st.warning("Your Resume is ready, but a Job Description is required for this analysis. Upload it above to continue.")
            return

        if loading_key:
            st.session_state[loading_key] = True

        SessionManager.queue_question(question)
        st.rerun()

    def _render_message(self, message: dict, index: int):
        with st.chat_message(message["role"]):
            ats_score = self._extract_ats_score(message["content"]) if message["role"] == "assistant" else None
            
            # Show ATS score as bullet chart if present
            if ats_score:
                self._render_bullet_chart(int(ats_score))

            st.markdown(message["content"])

            sources = message.get("sources") or []
            if sources:
                with st.expander("▾ Sources"):
                    for line in self._format_sources(sources):
                        st.markdown(line)

    def _render_bullet_chart(self, score: int):
        """Render a bullet chart for ATS score visualization."""
        zone_colors = ["#EF4444", "#F59E0B", "#22C55E"]  # Red, Amber, Green - fixed zone bands
        if score <= 50:
            measure_color = "#EF4444"
        elif score <= 75:
            measure_color = "#F59E0B"
        else:
            measure_color = "#22C55E"
        
        # Calculate widths (each zone is 33.33%)
        zone_width = 100 / 3
        measure_width = min(score, 100)
        target_position = 75  # Target at 75%
        
        st.markdown(
            f"""
            <div class="bullet-chart" role="img" aria-label="ATS Score: {score}/100">
                <div class="bullet-ranges" style="display: flex; height: 100%;">
                    <div class="bullet-range" style="flex: 1; background: {zone_colors[0]}; min-width: {zone_width}%;"></div>
                    <div class="bullet-range" style="flex: 1; background: {zone_colors[1]}; min-width: {zone_width}%;"></div>
                    <div class="bullet-range" style="flex: 1; background: {zone_colors[2]}; min-width: {zone_width}%;"></div>
                </div>
                <div class="bullet-measure" style="position: absolute; top: 4px; bottom: 4px; left: 0; width: {measure_width}%; background: {measure_color}; border-radius: 2px; box-shadow: 0 0 0 1px rgba(255,255,255,0.2);"></div>
                <div class="bullet-target" style="position: absolute; top: 0; bottom: 0; left: {target_position}%; width: 3px; background: var(--text); box-shadow: 0 0 0 1px rgba(0,0,0,0.3);"></div>
            </div>
            <div class="bullet-labels">
                <span>Poor (0-50)</span>
                <span>Fair (51-75)</span>
                <span>Good (76-100)</span>
            </div>
            <div style="text-align: right; margin-top: 4px; font-weight: 700; color: {measure_color}; font-size: 0.9rem;">
                Your Score: {score}/100 &nbsp;|&nbsp; Target: 75+
            </div>
            """,
            unsafe_allow_html=True,
        )

    # ---------------- Formatting helpers ----------------

    @staticmethod
    def _extract_ats_score(text: str):
        match = _ATS_SCORE_PATTERN.search(text)
        if match and "ats" in text.lower():
            return match.group(1)
        return None

    @staticmethod
    def _format_sources(sources: list) -> list:
        """Turn whatever shape the backend returns into clean, readable lines.

        Never prints a raw dict to the user.
        """
        lines = []
        for source in sources:
            if isinstance(source, dict):
                name = source.get("document_name") or source.get("filename") or "Document"
                chunk = source.get("chunk_id")
                if chunk is not None:
                    lines.append(f"📄 **{name}** &nbsp;·&nbsp; Chunk {chunk}")
                else:
                    lines.append(f"📄 **{name}**")
            else:
                lines.append(f"📄 {source}")
        return lines
