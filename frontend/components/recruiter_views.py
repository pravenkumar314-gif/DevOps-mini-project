"""
Obsidian & Amber Recruiter Platform UI Views.

Implements the Team 1 Resume Screening & Job Matching Platform views
using the exact same 3D motion-driven Obsidian & Amber visual system
as the existing 3PigeonAI Career Co-Pilot interface.
"""

import csv
import html
import io
import streamlit as st

from frontend.components.pigeon_svg import render_pigeon_emoji_raw
from frontend.services.api_client import APIClient
from frontend.utils.session_manager import SessionManager


def _esc(value) -> str:
    return html.escape(str(value or ""))


def _render_hero(title_prefix: str, title_accent: str, subtitle: str) -> None:
    hero_html = f"""<div class="hero animate-entrance-rise" style="display: grid; grid-template-columns: 320px 1fr; gap: 48px; align-items: center; padding: 32px 12px 48px;">
<div class="hero-3d" aria-hidden="true">
<div class="hero-3d-inner">
<div class="hero-3d-ring"></div>
<div class="hero-3d-ring"></div>
<div class="hero-3d-ring"></div>
<div class="hero-3d-ring"></div>
<div class="hero-3d-face front">{render_pigeon_emoji_raw(80)}</div>
<div class="hero-3d-face back"></div>
<div class="hero-3d-orbit"><span class="hero-3d-dot d1"></span></div>
<div class="hero-3d-orbit"><span class="hero-3d-dot d2"></span></div>
<div class="hero-3d-orbit"><span class="hero-3d-dot d3"></span></div>
<div class="hero-3d-orbit"><span class="hero-3d-dot d4"></span></div>
</div>
</div>
<div>
<div class="hero-title">{_esc(title_prefix)} <span>{_esc(title_accent)}</span></div>
<div class="hero-subtitle animate-entrance-rise delay-1">{_esc(subtitle)}</div>
</div>
</div>"""
    st.markdown(hero_html, unsafe_allow_html=True)


def _render_bullet_chart(score: float, cutoff: float = 75.0, label: str = "Suitability Score") -> None:
    score_val = max(0.0, min(100.0, float(score)))
    target_pos = max(0.0, min(100.0, float(cutoff)))
    if score_val <= 50:
        measure_color = "#EF4444"
    elif score_val < target_pos:
        measure_color = "#F59E0B"
    else:
        measure_color = "#22C55E"

    zone_width = 100 / 3
    chart_html = f"""<div class="bullet-chart" role="img" aria-label="{_esc(label)}: {score_val:.1f}/100">
<div class="bullet-ranges" style="display: flex; height: 100%;">
<div class="bullet-range" style="flex: 1; background: #EF4444; min-width: {zone_width}%;"></div>
<div class="bullet-range" style="flex: 1; background: #F59E0B; min-width: {zone_width}%;"></div>
<div class="bullet-range" style="flex: 1; background: #22C55E; min-width: {zone_width}%;"></div>
</div>
<div class="bullet-measure" style="position: absolute; top: 4px; bottom: 4px; left: 0; width: {score_val:.1f}%; background: {measure_color}; border-radius: 2px; box-shadow: 0 0 0 1px rgba(255,255,255,0.2);"></div>
<div class="bullet-target" style="position: absolute; top: 0; bottom: 0; left: {target_pos:.1f}%; width: 3px; background: var(--text); box-shadow: 0 0 0 1px rgba(0,0,0,0.3);"></div>
</div>
<div class="bullet-labels">
<span>Poor (0-50)</span>
<span>Fair (51-75)</span>
<span>Good (76-100)</span>
</div>
<div style="text-align: right; margin-top: 4px; font-weight: 700; color: {measure_color}; font-size: 0.9rem;">
{_esc(label)}: {score_val:.1f}/100 &nbsp;|&nbsp; Cutoff: {target_pos:.0f}+
</div>"""
    st.markdown(chart_html, unsafe_allow_html=True)


def _render_skill_chips(skills: list[str], variant: str = "amber", max_items: int = 30) -> str:
    if not skills:
        return '<span class="card-muted">None listed</span>'
    cls_map = {
        "amber": "skill-chip",
        "matched": "skill-chip skill-chip-matched",
        "missing": "skill-chip skill-chip-missing",
    }
    chip_cls = cls_map.get(variant, "skill-chip")
    chips = "".join(f'<span class="{chip_cls}">{_esc(s)}</span>' for s in skills[:max_items])
    extra = len(skills) - max_items
    if extra > 0:
        chips += f'<span class="skill-chip">+{extra} more</span>'
    return f'<div class="skill-chip-wrap">{chips}</div>'


def _status_pill_html(status: str, manual_override: bool = False) -> str:
    tag = " · Override" if manual_override else ""
    if status == "Shortlisted":
        return f'<span class="ats-pill" style="margin-bottom:0;">✓ Shortlisted{_esc(tag)}</span>'
    return f'<span class="status-pill offline" style="padding:7px 16px;">✕ Rejected{_esc(tag)}</span>'


def _split_comma_list(raw: str) -> list[str]:
    return [item.strip() for item in raw.split(",") if item.strip()]


def _set_flash(kind: str, message: str) -> None:
    st.session_state["recruiter_flash"] = (kind, message)


def _show_flash() -> None:
    flash = st.session_state.pop("recruiter_flash", None)
    if not flash:
        return
    kind, message = flash
    if kind == "success":
        st.success(message)
    elif kind == "warning":
        st.warning(message)
    else:
        st.info(message)


class RecruiterViews:
    """Renders all Recruiter Platform views inside the Obsidian & Amber theme."""

    @classmethod
    def render(cls, active_nav: str, api: APIClient) -> None:
        if active_nav == "candidates":
            cls._render_candidates_view(api)
        elif active_nav == "jobs":
            cls._render_jobs_view(api)
        elif active_nav == "dashboard":
            cls._render_dashboard_view(api)
        elif active_nav == "search":
            cls._render_search_view(api)
        elif active_nav == "history":
            cls._render_history_view(api)
        elif active_nav == "report":
            from frontend.components.report_view import ReportView
            ReportView.render()

    # ------------------------------------------------------------------
    # 1. Candidate PDF Upload & Extraction
    # ------------------------------------------------------------------

    @classmethod
    def _render_candidates_view(cls, api: APIClient) -> None:
        _render_hero(
            "Upload. Extract.",
            "Profile.",
            "Upload candidate PDF resumes to automatically extract skills, qualifications, experience, and certifications",
        )
        _show_flash()

        jobs_resp = api.list_jobs()
        jobs = jobs_resp.get("jobs", []) if jobs_resp.get("success") else []

        col1, col2 = st.columns([1.35, 1], gap="large")

        with col1:
            with st.container(border=True):
                st.markdown(
                    '<div style="font-size:1.8rem">📥</div>'
                    '<div class="card-title" style="margin-top:8px">Candidate Resume Upload (PDF)</div>'
                    '<div class="card-muted">Upload one or multiple candidate resumes in PDF format</div>',
                    unsafe_allow_html=True,
                )

                uploaded_pdfs = st.file_uploader(
                    "Choose Candidate PDF Resumes",
                    type=["pdf"],
                    accept_multiple_files=True,
                    key="recruiter_candidate_pdfs",
                    label_visibility="collapsed",
                )

                job_options: dict[str, int | None] = {"Candidate Pool Only (Screen Later)": None}
                for job in jobs:
                    job_options[f"Apply to #{job['id']} — {job['title']}"] = job["id"]

                selected_job_label = st.selectbox(
                    "Optional: Apply & Screen Immediately Against a Job Opening",
                    options=list(job_options.keys()),
                    key="candidate_apply_job_select",
                )
                target_job_id = job_options[selected_job_label]

                if not uploaded_pdfs:
                    st.markdown(
                        '<div class="upload-zone">'
                        '<div class="upload-icon">📄</div>'
                        '<div class="upload-caption">Drop candidate PDF resumes here (single or batch)</div>'
                        '</div>',
                        unsafe_allow_html=True,
                    )
                else:
                    total_kb = sum(f.size for f in uploaded_pdfs) / 1024
                    names_preview = ", ".join(f.name for f in uploaded_pdfs[:4])
                    if len(uploaded_pdfs) > 4:
                        names_preview += f" (+{len(uploaded_pdfs) - 4} more)"
                    st.markdown(
                        f'<div class="file-chip"><b>📑 {len(uploaded_pdfs)} PDF file(s) ready</b><br>'
                        f'<span class="card-muted">{_esc(names_preview)} · {total_kb:.1f} KB total</span></div>',
                        unsafe_allow_html=True,
                    )

                    btn_text = (
                        "Upload, Extract & Screen Now"
                        if target_job_id is not None
                        else "Upload & Extract Candidate Profiles"
                    )
                    if st.button(btn_text, key="btn_upload_candidate_pdfs", use_container_width=True):
                        with st.spinner("Parsing PDFs, extracting profiles, and generating embeddings..."):
                            res = api.upload_candidate_resumes(uploaded_pdfs, job_id=target_job_id)
                        if res.get("success") is False:
                            st.error(res.get("message", "Candidate upload failed."))
                        else:
                            msg = f"Processed {res.get('uploaded_count', 0)} resume(s) successfully!"
                            if res.get("errors"):
                                errs = "; ".join(f"{e['filename']}: {e['error']}" for e in res["errors"])
                                msg += f" Warnings: {errs}"
                            if target_job_id is not None and res.get("applications"):
                                SessionManager.set_selected_job_id(target_job_id)
                                SessionManager.set_selected_run_id(res["applications"][0].get("run_id"))
                                msg += " Application matching recorded in Screening Dashboard & History."
                            _set_flash("success", msg)
                            st.rerun()

        with col2:
            with st.container(border=True):
                st.markdown(
                    '<div style="font-size:1.8rem">🔄</div>'
                    '<div class="card-title" style="margin-top:8px">Workspace Sync & Intake</div>'
                    '<div class="card-muted">Import resumes or job descriptions previously uploaded in Chat & Analyze</div>',
                    unsafe_allow_html=True,
                )
                st.markdown(
                    '<div class="side-callout" style="text-align:left; margin-bottom:14px;">'
                    'Keep your Career Co-Pilot uploads intact while syncing existing PDF/DOCX files into the recruitment database for screening and skill search.'
                    '</div>',
                    unsafe_allow_html=True,
                )
                if st.button("🔄 Import Workspace Uploads", key="btn_sync_workspace", use_container_width=True):
                    with st.spinner("Scanning workspace uploads..."):
                        sync_res = api.sync_existing_uploads()
                    if sync_res.get("success") is False:
                        st.error(sync_res.get("message", "Sync failed."))
                    else:
                        sync_msg = (
                            f"Imported {sync_res.get('imported_candidates', 0)} resume(s) and "
                            f"{sync_res.get('imported_jobs', 0)} job(s). "
                            f"(Skipped {sync_res.get('skipped_candidates', 0)} existing resume(s), "
                            f"{sync_res.get('skipped_jobs', 0)} existing job(s).)"
                        )
                        if sync_res.get("errors"):
                            sync_msg += " Errors: " + "; ".join(sync_res["errors"])
                        _set_flash("success", sync_msg)
                        st.rerun()

        # Extracted Candidate Profiles Pool
        with st.container(border=True):
            st.markdown('<div class="section-label">Extracted Candidate Profiles</div>', unsafe_allow_html=True)
            cand_resp = api.list_candidates()
            if cand_resp.get("success") is False:
                st.error(cand_resp.get("message", "Failed to load candidates."))
                return

            candidates = cand_resp.get("candidates", [])
            st.caption(f"Total Candidates in Pool: {len(candidates)}")

            if not candidates:
                st.info("No candidate resumes in the pool yet. Upload PDF resumes above or sync workspace uploads.")
                return

            for cand in candidates:
                cls._render_candidate_profile_card(cand, api)

    @classmethod
    def _render_candidate_profile_card(cls, cand: dict, api: APIClient) -> None:
        exp_years = float(cand.get("experience_years", 0.0) or 0.0)
        exp_badge = f"{exp_years:.1f} yrs exp" if exp_years > 0 else "Entry / Fresher"
        skills_count = len(cand.get("skills", []))
        certs_count = len(cand.get("certifications", []))

        header_html = f"""<div class="recruiter-card-header">
<div>
<div class="card-title">{_esc(cand.get('candidate_name'))}</div>
<div class="card-muted">📄 {_esc(cand.get('filename'))} · {_esc(exp_badge)} · {skills_count} skills · {certs_count} certification(s)</div>
</div>
<div class="card-muted" style="text-align:right;">{_esc(cand.get('email') or 'No email')}</div>
</div>"""
        st.markdown(header_html, unsafe_allow_html=True)
        st.markdown(_render_skill_chips(cand.get("skills", []), variant="amber"), unsafe_allow_html=True)

        with st.expander(f"▾ View Extracted Profile — {cand.get('candidate_name')} ({cand.get('filename')})"):
            c1, c2 = st.columns(2, gap="medium")
            with c1:
                st.markdown("**🎓 Qualifications**")
                quals = cand.get("qualifications", [])
                if quals:
                    for q in quals:
                        st.markdown(f"- {q}")
                else:
                    st.caption("No qualifications extracted.")

                st.markdown("**🏆 Certifications**")
                certs = cand.get("certifications", [])
                if certs:
                    for cert in certs:
                        st.markdown(f"- {cert}")
                else:
                    st.caption("No certifications listed.")

            with c2:
                st.markdown("**💼 Experience & Projects**")
                exps = cand.get("experience", [])
                if exps:
                    for ex in exps:
                        st.markdown(f"- {ex}")
                else:
                    st.caption("No work experience or project items extracted.")

                contact_bits = []
                if cand.get("email"):
                    contact_bits.append(f"Email: {cand['email']}")
                if cand.get("phone"):
                    contact_bits.append(f"Phone: {cand['phone']}")
                if cand.get("linkedin"):
                    contact_bits.append(f"LinkedIn: {cand['linkedin']}")
                if cand.get("github"):
                    contact_bits.append(f"GitHub: {cand['github']}")
                if contact_bits:
                    st.markdown("**📇 Contact**")
                    st.caption(" | ".join(contact_bits))

            col_del_spacer, col_del = st.columns([4, 1])
            with col_del:
                if st.button("🗑 Remove", key=f"del_cand_{cand['id']}", use_container_width=True):
                    res = api.delete_candidate(cand["id"])
                    if res.get("success") is False:
                        st.error(res.get("message", "Delete failed."))
                    else:
                        st.rerun()
        st.markdown('<hr class="subtle-divider" />', unsafe_allow_html=True)

    # ------------------------------------------------------------------
    # 2. Job Description Creation & Management
    # ------------------------------------------------------------------

    @classmethod
    def _render_jobs_view(cls, api: APIClient) -> None:
        _render_hero(
            "Define. Target.",
            "Match.",
            "Create structured job descriptions with required skills, experience thresholds, and screening criteria",
        )
        _show_flash()

        col1, col2 = st.columns([1.35, 1], gap="large")

        with col1:
            with st.container(border=True):
                st.markdown('<div class="section-label">Create Job Description</div>', unsafe_allow_html=True)
                with st.form("create_job_form", clear_on_submit=True):
                    title = st.text_input("Job Title *", placeholder="e.g., AI / Backend Python Engineer")
                    r1, r2, r3 = st.columns(3)
                    with r1:
                        department = st.text_input("Department", placeholder="Engineering")
                    with r2:
                        location = st.text_input("Location", placeholder="Chennai / Remote")
                    with r3:
                        employment_type = st.selectbox(
                            "Employment Type",
                            ["Full-time", "Internship", "Contract", "Part-time"],
                        )

                    req_skills_raw = st.text_input(
                        "Required Skills * (comma-separated)",
                        placeholder="Python, FastAPI, SQL, Machine Learning, Docker",
                    )
                    pref_skills_raw = st.text_input(
                        "Preferred / Bonus Skills (comma-separated)",
                        placeholder="LangGraph, AWS, Kubernetes, PyTorch",
                    )

                    q1, q2, q3 = st.columns([1.5, 1, 1])
                    with q1:
                        req_quals = st.text_input(
                            "Required Qualifications",
                            placeholder="B.Tech / Bachelor in Computer Science or AI",
                        )
                    with q2:
                        min_exp = st.number_input(
                            "Min Experience (Years)",
                            min_value=0.0,
                            max_value=30.0,
                            value=0.0,
                            step=0.5,
                        )
                    with q3:
                        cutoff = st.number_input(
                            "Shortlist Cutoff (/100)",
                            min_value=0.0,
                            max_value=100.0,
                            value=65.0,
                            step=5.0,
                        )

                    pref_certs_raw = st.text_input(
                        "Preferred Certifications (comma-separated, optional)",
                        placeholder="AWS Certified, IBM Data Analysis",
                    )
                    description = st.text_area(
                        "Job Description & Responsibilities *",
                        height=140,
                        placeholder="Describe the role responsibilities, tech stack, and ideal candidate background...",
                    )

                    submitted = st.form_submit_button("💼 Create Job Description", use_container_width=True)
                    if submitted:
                        req_skills = _split_comma_list(req_skills_raw)
                        if not title.strip() or len(description.strip()) < 10 or not req_skills:
                            st.warning("Please provide a Job Title, at least one Required Skill, and a Description (10+ chars).")
                        else:
                            payload = {
                                "title": title.strip(),
                                "department": department.strip(),
                                "location": location.strip(),
                                "employment_type": employment_type,
                                "description": description.strip(),
                                "required_skills": req_skills,
                                "preferred_skills": _split_comma_list(pref_skills_raw),
                                "required_qualifications": req_quals.strip(),
                                "min_experience_years": float(min_exp),
                                "preferred_certifications": _split_comma_list(pref_certs_raw),
                                "cutoff_score": float(cutoff),
                            }
                            with st.spinner("Creating job opening & generating semantic index..."):
                                res = api.create_job(payload)
                            if res.get("success") is False:
                                st.error(res.get("message", "Failed to create job."))
                            else:
                                created_job = res.get("job", {})
                                SessionManager.set_selected_job_id(created_job.get("id"))
                                _set_flash("success", f"Created Job Opening: {created_job.get('title')}")
                                st.rerun()

        with col2:
            with st.container(border=True):
                st.markdown(
                    '<div style="font-size:1.8rem">💼</div>'
                    '<div class="card-title" style="margin-top:8px">Or Upload JD Document</div>'
                    '<div class="card-muted">Upload a JD PDF/DOCX to auto-extract required skills & criteria</div>',
                    unsafe_allow_html=True,
                )
                jd_file = st.file_uploader(
                    "Choose JD PDF or DOCX",
                    type=["pdf", "docx"],
                    key="recruiter_jd_file_uploader",
                    label_visibility="collapsed",
                )
                jd_cutoff = st.slider(
                    "Shortlist Cutoff Score",
                    min_value=20,
                    max_value=95,
                    value=65,
                    step=5,
                    key="jd_upload_cutoff_slider",
                )
                if not jd_file:
                    st.markdown(
                        '<div class="upload-zone">'
                        '<div class="upload-icon">📥</div>'
                        '<div class="upload-caption">Drop a Job Description PDF/DOCX here</div>'
                        '</div>',
                        unsafe_allow_html=True,
                    )
                else:
                    st.markdown(
                        f'<div class="file-chip"><b>📄 {_esc(jd_file.name)}</b><br>'
                        f'<span class="card-muted">{jd_file.size / 1024:.1f} KB · Ready to parse</span></div>',
                        unsafe_allow_html=True,
                    )
                    if st.button("Upload & Extract JD", key="btn_upload_jd_pool", use_container_width=True):
                        with st.spinner("Parsing Job Description..."):
                            res = api.upload_job_pdf(jd_file, cutoff_score=float(jd_cutoff))
                        if res.get("success") is False:
                            st.error(res.get("message", "JD upload failed."))
                        else:
                            SessionManager.set_selected_job_id(res.get("job", {}).get("id"))
                            _set_flash("success", f"Imported JD: {res.get('job', {}).get('title')}")
                            st.rerun()

        # Saved Job Openings List
        with st.container(border=True):
            st.markdown('<div class="section-label">Active Job Openings</div>', unsafe_allow_html=True)
            jobs_resp = api.list_jobs()
            if jobs_resp.get("success") is False:
                st.error(jobs_resp.get("message", "Could not fetch job openings."))
                return

            jobs = jobs_resp.get("jobs", [])
            if not jobs:
                st.info("No job descriptions created yet. Create one using the form above.")
                return

            for job in jobs:
                meta_parts = [p for p in [job.get("department"), job.get("location"), job.get("employment_type")] if p]
                meta_parts.append(f"Min Exp: {job.get('min_experience_years', 0):.1f} yrs")
                meta_parts.append(f"Cutoff: {job.get('cutoff_score', 65):.0f}/100")
                st.markdown(
                    f'<div class="recruiter-card-header">'
                    f'<div><div class="card-title">💼 {_esc(job["title"])}</div>'
                    f'<div class="card-muted">{" · ".join(_esc(m) for m in meta_parts)}</div></div>'
                    f'<div class="card-muted">#{job["id"]} · {_esc(job.get("source_type", "created").title())}</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
                st.markdown(
                    f'<div class="card-muted" style="margin:6px 0 4px;">Required Skills:</div>'
                    + _render_skill_chips(job.get("required_skills", []), variant="amber"),
                    unsafe_allow_html=True,
                )
                if job.get("preferred_skills"):
                    st.markdown(
                        '<div class="card-muted" style="margin:6px 0 4px;">Preferred Skills:</div>'
                        + _render_skill_chips(job.get("preferred_skills", []), variant="matched"),
                        unsafe_allow_html=True,
                    )
                if job.get("required_qualifications"):
                    st.caption(f"Qualifications: {job['required_qualifications']}")

                b1, b2, _ = st.columns([1.4, 0.8, 2.8])
                with b1:
                    if st.button("🏆 Screen Candidates", key=f"screen_from_job_{job['id']}", use_container_width=True):
                        with st.spinner("Matching & ranking candidates..."):
                            scr = api.screen_job(job["id"])
                        if scr.get("success") is False:
                            st.warning(scr.get("message", "Could not screen job."))
                        else:
                            SessionManager.set_selected_job_id(job["id"])
                            SessionManager.set_selected_run_id(scr.get("run", {}).get("id"))
                            SessionManager.set_active_nav("dashboard")
                            st.rerun()
                with b2:
                    if st.button("🗑 Delete", key=f"del_job_{job['id']}", use_container_width=True):
                        del_res = api.delete_job(job["id"])
                        if del_res.get("success") is False:
                            st.error(del_res.get("message", "Delete failed."))
                        else:
                            st.rerun()
                st.markdown('<hr class="subtle-divider" />', unsafe_allow_html=True)

    # ------------------------------------------------------------------
    # 3. Screening, Ranking & Shortlisted / Rejected Dashboard
    # ------------------------------------------------------------------

    @classmethod
    def _render_dashboard_view(cls, api: APIClient) -> None:
        _render_hero(
            "Screen. Rank.",
            "Shortlist.",
            "Resume-to-job matching algorithm generating suitability rankings and shortlisted vs rejected candidate insights",
        )
        _show_flash()

        jobs_resp = api.list_jobs()
        jobs = jobs_resp.get("jobs", []) if jobs_resp.get("success") else []
        cand_resp = api.list_candidates()
        total_pool = cand_resp.get("total_pool", 0) if cand_resp.get("success") else 0

        if not jobs:
            with st.container(border=True):
                st.markdown('<div class="section-label">Get Started</div>', unsafe_allow_html=True)
                st.info("Create or upload a Job Description first, then run candidate screening.")
                if st.button("💼 Go to Job Descriptions", key="dash_to_jobs"):
                    SessionManager.set_active_nav("jobs")
                    st.rerun()
            return

        # Screening Control Card
        with st.container(border=True):
            st.markdown('<div class="section-label">Resume-to-Job Matching Engine</div>', unsafe_allow_html=True)
            job_map = {job["id"]: job for job in jobs}
            job_ids = [job["id"] for job in jobs]

            current_job_id = SessionManager.get_selected_job_id()
            if current_job_id not in job_map:
                current_job_id = job_ids[0]
                SessionManager.set_selected_job_id(current_job_id)

            c_job, c_cut, c_btn = st.columns([2, 1.2, 1.3], gap="medium")
            with c_job:
                selected_job_id = st.selectbox(
                    "Target Job Opening",
                    options=job_ids,
                    index=job_ids.index(current_job_id),
                    format_func=lambda jid: f"#{jid} — {job_map[jid]['title']} ({len(job_map[jid]['required_skills'])} req. skills)",
                    key="dash_job_selector",
                )
                if selected_job_id != SessionManager.get_selected_job_id():
                    SessionManager.set_selected_job_id(selected_job_id)
                    SessionManager.set_selected_run_id(None)

            selected_job = job_map[selected_job_id]
            with c_cut:
                cutoff = st.slider(
                    "Shortlist Cutoff Score",
                    min_value=20,
                    max_value=95,
                    value=int(selected_job.get("cutoff_score", 65)),
                    step=5,
                    key=f"dash_cutoff_{selected_job_id}",
                )
            with c_btn:
                st.markdown("<div style='height: 26px;'></div>", unsafe_allow_html=True)
                if st.button(
                    f"🚀 Screen All ({total_pool})",
                    key="btn_run_screening",
                    use_container_width=True,
                ):
                    with st.spinner("Running hybrid skill + semantic + experience matching..."):
                        scr = api.screen_job(selected_job_id, cutoff_score=float(cutoff))
                    if scr.get("success") is False:
                        st.error(scr.get("message", "Screening failed."))
                    else:
                        SessionManager.set_selected_run_id(scr.get("run", {}).get("id"))
                        _set_flash("success", "Screening & ranking completed!")
                        st.rerun()

            st.markdown(
                '<div class="card-muted" style="margin-top:6px;">Required Skills:</div>'
                + _render_skill_chips(selected_job.get("required_skills", []), variant="amber"),
                unsafe_allow_html=True,
            )

        # Fetch Dashboard Data
        dash_resp = api.get_dashboard(
            job_id=selected_job_id,
            run_id=SessionManager.get_selected_run_id(),
        )
        if dash_resp.get("success") is False:
            st.error(dash_resp.get("message", "Failed to load dashboard."))
            return

        run = dash_resp.get("run")
        summary = dash_resp.get("summary", {})
        shortlisted = dash_resp.get("shortlisted", [])
        rejected = dash_resp.get("rejected", [])
        all_ranked = dash_resp.get("all_ranked", [])

        if not run:
            with st.container(border=True):
                st.markdown('<div class="section-label">Screening Results</div>', unsafe_allow_html=True)
                st.info(
                    f"No screening run has been executed for '{selected_job['title']}' yet. "
                    "Click '🚀 Screen All' above to evaluate and rank all uploaded candidate resumes."
                )
            return

        # KPI Cards Row
        k1, k2, k3, k4 = st.columns(4, gap="medium")
        kpis = [
            (k1, "Total Screened", str(summary.get("total_candidates", 0)), "#F5F5F7", f"Cutoff: {run['cutoff_score']:.0f}/100"),
            (k2, "Shortlisted", str(summary.get("shortlisted_count", 0)), "#22C55E", "Ready for next round"),
            (k3, "Rejected", str(summary.get("rejected_count", 0)), "#EF4444", "Below threshold"),
            (k4, "Top / Avg Score", f"{summary.get('top_score', 0):.1f} / {summary.get('average_score', 0):.1f}", "#FFB340", f"Run #{run['id']} · {run['created_at']}"),
        ]
        for col, label, val, color, sub in kpis:
            with col:
                with st.container(border=True):
                    st.markdown(
                        f'<div class="card-muted" style="text-transform:uppercase;letter-spacing:1px;font-size:.72rem;">{_esc(label)}</div>'
                        f'<div style="font-size:2rem;font-weight:800;color:{color};margin:6px 0 4px;">{_esc(val)}</div>'
                        f'<div class="card-muted" style="font-size:.76rem;">{_esc(sub)}</div>',
                        unsafe_allow_html=True,
                    )

        # Shortlisted & Rejected Tabs Dashboard
        with st.container(border=True):
            st.markdown('<div class="section-label">Shortlisted & Rejected Dashboard</div>', unsafe_allow_html=True)
            tab_short, tab_rej, tab_all = st.tabs(
                [
                    f"✅ Shortlisted ({len(shortlisted)})",
                    f"❌ Rejected ({len(rejected)})",
                    f"🏆 All Ranked ({len(all_ranked)})",
                ]
            )

            with tab_short:
                cls._render_application_list(shortlisted, run["cutoff_score"], api, "short", empty_msg="No candidates met the shortlist cutoff for this run.")

            with tab_rej:
                cls._render_application_list(rejected, run["cutoff_score"], api, "rej", empty_msg="No rejected candidates in this screening run.")

            with tab_all:
                cls._render_application_list(all_ranked, run["cutoff_score"], api, "all", empty_msg="No screening results found.")

    @classmethod
    def _render_application_list(
        cls,
        applications: list[dict],
        cutoff_score: float,
        api: APIClient,
        tab_prefix: str,
        empty_msg: str,
    ) -> None:
        if not applications:
            st.info(empty_msg)
            return

        for app in applications:
            app_id = app["id"]
            rank = app["rank"]
            pill = _status_pill_html(app["status"], app.get("manual_override", False))

            top_html = f"""<div class="recruiter-card-header">
<div>
<div class="card-title"><span class="rank-badge">#{rank}</span> {_esc(app['candidate_name'])}</div>
<div class="card-muted">📄 {_esc(app['candidate_filename'])} · {_esc(app.get('candidate_email') or 'No email')} · {app.get('candidate_experience_years', 0.0):.1f} yrs exp</div>
</div>
<div>{pill}</div>
</div>"""
            st.markdown(top_html, unsafe_allow_html=True)

            _render_bullet_chart(app["suitability_score"], cutoff=cutoff_score, label="Suitability Score")

            breakdown_html = (
                f'<div class="breakdown-row">'
                f'<span>🎯 Skills: <b>{app["skill_score"]:.0f}%</b></span>'
                f'<span>🧠 Semantic Fit: <b>{app["semantic_score"]:.0f}%</b></span>'
                f'<span>💼 Experience: <b>{app["experience_score"]:.0f}%</b></span>'
                f'<span>🎓 Qualifications: <b>{app["qualification_score"]:.0f}%</b></span>'
                f'<span>🏆 Certifications: <b>{app["certification_score"]:.0f}%</b></span>'
                f'</div>'
            )
            st.markdown(breakdown_html, unsafe_allow_html=True)

            col_m, col_miss = st.columns(2, gap="medium")
            with col_m:
                st.markdown(
                    '<div class="card-muted" style="margin:6px 0 4px;">Matched Skills</div>'
                    + _render_skill_chips(app.get("matched_skills", []), variant="matched"),
                    unsafe_allow_html=True,
                )
            with col_miss:
                st.markdown(
                    '<div class="card-muted" style="margin:6px 0 4px;">Missing Required Skills</div>'
                    + _render_skill_chips(app.get("missing_skills", []), variant="missing"),
                    unsafe_allow_html=True,
                )

            st.markdown(
                f'<div class="side-callout" style="text-align:left;margin-top:10px;">'
                f'<b>Recommendation:</b> {_esc(app.get("recommendation"))}</div>',
                unsafe_allow_html=True,
            )

            with st.expander(f"▾ Candidate Details & Actions — #{rank} {app['candidate_name']}"):
                d1, d2 = st.columns(2, gap="medium")
                with d1:
                    st.markdown("**🎓 Qualifications**")
                    for q in app.get("candidate_qualifications", []) or ["None extracted"]:
                        st.markdown(f"- {q}")
                    st.markdown("**🏆 Certifications**")
                    for c in app.get("candidate_certifications", []) or ["None listed"]:
                        st.markdown(f"- {c}")
                with d2:
                    st.markdown("**💼 Experience & Projects**")
                    for ex in app.get("candidate_experience", []) or ["None extracted"]:
                        st.markdown(f"- {ex}")

                if app.get("ai_review"):
                    st.markdown("**✨ AI Recruiter Brief**")
                    st.info(app["ai_review"])

                a1, a2, _ = st.columns([1.2, 1.3, 1.5])
                target_status = "Rejected" if app["status"] == "Shortlisted" else "Shortlisted"
                btn_label = "❌ Move to Rejected" if app["status"] == "Shortlisted" else "✅ Move to Shortlisted"
                with a1:
                    if st.button(btn_label, key=f"toggle_{tab_prefix}_{app_id}", use_container_width=True):
                        upd = api.update_application_status(app_id, target_status)
                        if upd.get("success") is False:
                            st.error(upd.get("message", "Could not update status."))
                        else:
                            st.rerun()
                with a2:
                    if st.button("✨ AI Deep Review", key=f"airev_{tab_prefix}_{app_id}", use_container_width=True):
                        with st.spinner("Generating AI recruiter brief..."):
                            rev = api.generate_ai_review(app_id)
                        if rev.get("success") is False:
                            st.error(rev.get("message", "AI review failed."))
                        else:
                            st.rerun()

            st.markdown('<hr class="subtle-divider" />', unsafe_allow_html=True)

    # ------------------------------------------------------------------
    # 4. Skill-Based Candidate Search & Filters
    # ------------------------------------------------------------------

    @classmethod
    def _render_search_view(cls, api: APIClient) -> None:
        _render_hero(
            "Filter. Discover.",
            "Hire.",
            "Search the candidate pool with skill-based filters, experience thresholds, and job suitability status",
        )

        # Initial call to get full skill vocabulary
        base_resp = api.list_candidates()
        if base_resp.get("success") is False:
            st.error(base_resp.get("message", "Could not fetch candidates."))
            return

        available_skills = base_resp.get("available_skills", [])
        jobs_resp = api.list_jobs()
        jobs = jobs_resp.get("jobs", []) if jobs_resp.get("success") else []

        with st.container(border=True):
            st.markdown('<div class="section-label">Skill-Based Filters</div>', unsafe_allow_html=True)
            f1, f2 = st.columns([2, 1], gap="medium")
            with f1:
                selected_skills = st.multiselect(
                    "Filter by Extracted Skills",
                    options=available_skills,
                    placeholder="Select skills (e.g., Python, SQL, PyTorch)...",
                    key="skill_search_multiselect",
                )
            with f2:
                custom_skills_raw = st.text_input(
                    "Additional Skill Keywords",
                    placeholder="e.g., FastAPI, Docker",
                    key="skill_search_custom",
                )

            f3, f4, f5 = st.columns([1.4, 1, 1], gap="medium")
            with f3:
                query = st.text_input(
                    "Keyword Search (Name, Qualification, Certification, Project)",
                    placeholder="Search across extracted candidate profiles...",
                    key="skill_search_query",
                )
            with f4:
                match_mode = st.radio(
                    "Skill Match Mode",
                    options=["all", "any"],
                    format_func=lambda m: "Match ALL skills" if m == "all" else "Match ANY skill",
                    horizontal=True,
                    key="skill_search_mode",
                )
            with f5:
                min_exp = st.number_input(
                    "Min Experience (Years)",
                    min_value=0.0,
                    max_value=30.0,
                    value=0.0,
                    step=0.5,
                    key="skill_search_min_exp",
                )

            job_filter_opts: dict[str, int | None] = {"Latest Screening (Any Job)": None}
            for j in jobs:
                job_filter_opts[f"#{j['id']} — {j['title']}"] = j["id"]

            j1, j2, j3 = st.columns([1.5, 1, 1], gap="medium")
            with j1:
                job_label = st.selectbox(
                    "Job Score Context",
                    options=list(job_filter_opts.keys()),
                    key="skill_search_job_ctx",
                )
            with j2:
                status_filter = st.selectbox(
                    "Screening Status",
                    options=["All", "Shortlisted", "Rejected"],
                    key="skill_search_status",
                )
            with j3:
                min_score = st.slider(
                    "Min Suitability Score",
                    min_value=0,
                    max_value=100,
                    value=0,
                    step=5,
                    key="skill_search_min_score",
                )

        combined_skills = list(dict.fromkeys(selected_skills + _split_comma_list(custom_skills_raw)))
        results_resp = api.list_candidates(
            skills=combined_skills,
            match_mode=match_mode,
            query=query,
            min_experience=float(min_exp),
            job_id=job_filter_opts[job_label],
            status=status_filter,
            min_score=float(min_score) if min_score > 0 else None,
        )

        if results_resp.get("success") is False:
            st.error(results_resp.get("message", "Search failed."))
            return

        matches = results_resp.get("candidates", [])
        total_pool = results_resp.get("total_pool", 0)

        with st.container(border=True):
            st.markdown('<div class="section-label">Matching Candidates</div>', unsafe_allow_html=True)
            st.caption(f"Showing {len(matches)} of {total_pool} candidate(s)")

            if not matches:
                st.info("No candidates matched the active skill filters. Try relaxing one or more criteria.")
                return

            filter_lower = {s.lower() for s in combined_skills}
            for cand in matches:
                score = cand.get("latest_score")
                st_status = cand.get("latest_status")
                status_badge = _status_pill_html(st_status) if st_status else '<span class="skill-chip">Not Screened Yet</span>'
                score_note = f" · Score: {score:.1f}/100 ({cand.get('latest_job_title')})" if score is not None else ""

                st.markdown(
                    f'<div class="recruiter-card-header">'
                    f'<div><div class="card-title">{_esc(cand["candidate_name"])}</div>'
                    f'<div class="card-muted">📄 {_esc(cand["filename"])} · {cand.get("experience_years", 0.0):.1f} yrs exp{_esc(score_note)}</div></div>'
                    f'<div>{status_badge}</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )

                # Highlight matched filter skills in green, others in amber
                matched_filter = [s for s in cand.get("skills", []) if any(f in s.lower() or s.lower() in f for f in filter_lower)]
                other_skills = [s for s in cand.get("skills", []) if s not in matched_filter]
                chips_html = ""
                if matched_filter:
                    chips_html += _render_skill_chips(matched_filter, variant="matched")
                if other_skills:
                    chips_html += _render_skill_chips(other_skills, variant="amber")
                st.markdown(chips_html, unsafe_allow_html=True)

                with st.expander(f"▾ Details — {cand['candidate_name']}"):
                    if cand.get("qualifications"):
                        st.markdown("**Qualifications:** " + " | ".join(cand["qualifications"][:3]))
                    if cand.get("certifications"):
                        st.markdown("**Certifications:** " + " | ".join(cand["certifications"][:4]))
                    if cand.get("experience"):
                        st.markdown("**Experience / Projects:**")
                        for ex in cand["experience"][:5]:
                            st.markdown(f"- {ex}")
                st.markdown('<hr class="subtle-divider" />', unsafe_allow_html=True)

    # ------------------------------------------------------------------
    # 5. History of Job Applications & Matching Results
    # ------------------------------------------------------------------

    @classmethod
    def _render_history_view(cls, api: APIClient) -> None:
        _render_hero(
            "Track. Audit.",
            "Review.",
            "Complete persistent history of screening runs, job applications, suitability scores, and decisions",
        )

        jobs_resp = api.list_jobs()
        jobs = jobs_resp.get("jobs", []) if jobs_resp.get("success") else []

        with st.container(border=True):
            st.markdown('<div class="section-label">Filter History</div>', unsafe_allow_html=True)
            h1, h2 = st.columns([1.6, 1], gap="medium")
            job_opts: dict[str, int | None] = {"All Job Openings": None}
            for j in jobs:
                job_opts[f"#{j['id']} — {j['title']}"] = j["id"]

            with h1:
                selected_job_label = st.selectbox("Job Opening", options=list(job_opts.keys()), key="hist_job_filter")
            with h2:
                status_filter = st.selectbox("Decision Status", options=["All", "Shortlisted", "Rejected"], key="hist_status_filter")

        hist_resp = api.get_history(
            job_id=job_opts[selected_job_label],
            status=status_filter if status_filter != "All" else None,
        )
        if hist_resp.get("success") is False:
            st.error(hist_resp.get("message", "Could not retrieve history."))
            return

        runs = hist_resp.get("runs", [])
        applications = hist_resp.get("applications", [])

        # Screening Runs Timeline
        with st.container(border=True):
            st.markdown('<div class="section-label">Screening Runs Log</div>', unsafe_allow_html=True)
            if not runs:
                st.info("No screening runs recorded yet.")
            else:
                for run in runs[:15]:
                    r1, r2 = st.columns([3.5, 1])
                    with r1:
                        st.markdown(
                            f'<div class="card-title">Run #{run["id"]} — {_esc(run["job_title"])}</div>'
                            f'<div class="card-muted">🕒 {_esc(run["created_at"])} · '
                            f'Screened: {run["total_candidates"]} · '
                            f'<span style="color:#22C55E;">Shortlisted: {run["shortlisted_count"]}</span> · '
                            f'<span style="color:#EF4444;">Rejected: {run["rejected_count"]}</span> · '
                            f'Avg: {run["average_score"]:.1f} · Top: {run["top_score"]:.1f}</div>',
                            unsafe_allow_html=True,
                        )
                    with r2:
                        if st.button("Open Dashboard", key=f"open_run_{run['id']}", use_container_width=True):
                            SessionManager.set_selected_job_id(run["job_id"])
                            SessionManager.set_selected_run_id(run["id"])
                            SessionManager.set_active_nav("dashboard")
                            st.rerun()
                    st.markdown('<hr class="subtle-divider" />', unsafe_allow_html=True)

        # Full Application & Matching Results History
        with st.container(border=True):
            head_col, dl_col = st.columns([3, 1])
            with head_col:
                st.markdown('<div class="section-label">Job Applications & Matching History</div>', unsafe_allow_html=True)
            with dl_col:
                if applications:
                    csv_buf = io.StringIO()
                    writer = csv.writer(csv_buf)
                    writer.writerow(
                        [
                            "Application ID", "Run ID", "Applied At", "Job Title",
                            "Candidate Name", "Resume File", "Rank", "Suitability Score",
                            "Skill Score", "Semantic Score", "Experience Score",
                            "Qualification Score", "Certification Score", "Status",
                            "Matched Skills", "Missing Skills", "Recommendation",
                        ]
                    )
                    for a in applications:
                        writer.writerow(
                            [
                                a["id"], a.get("run_id"), a["applied_at"], a["job_title"],
                                a["candidate_name"], a["candidate_filename"], a["rank"],
                                a["suitability_score"], a["skill_score"], a["semantic_score"],
                                a["experience_score"], a["qualification_score"], a["certification_score"],
                                a["status"], "; ".join(a.get("matched_skills", [])),
                                "; ".join(a.get("missing_skills", [])), a["recommendation"],
                            ]
                        )
                    st.download_button(
                        "⬇ Export CSV",
                        data=csv_buf.getvalue(),
                        file_name="3pigeonai_matching_history.csv",
                        mime="text/csv",
                        use_container_width=True,
                    )

            if not applications:
                st.info("No matching history records found for the selected filter.")
                return

            table_rows = [
                {
                    "Run": f"#{a['run_id']}" if a.get("run_id") else "-",
                    "Timestamp": a["applied_at"],
                    "Job Opening": a["job_title"],
                    "Candidate": a["candidate_name"],
                    "Resume": a["candidate_filename"],
                    "Rank": f"#{a['rank']}",
                    "Score": f"{a['suitability_score']:.1f}/100",
                    "Skills %": f"{a['skill_score']:.0f}%",
                    "Semantic %": f"{a['semantic_score']:.0f}%",
                    "Status": a["status"],
                }
                for a in applications
            ]
            st.dataframe(table_rows, use_container_width=True, hide_index=True)

            with st.expander("▾ Detailed Matching Audit Log"):
                for a in applications[:40]:
                    st.markdown(
                        f"**{a['applied_at']}** · **#{a['rank']} {a['candidate_name']}** → *{a['job_title']}* · "
                        f"**{a['suitability_score']:.1f}/100 ({a['status']})**"
                    )
                    st.caption(a["recommendation"])
