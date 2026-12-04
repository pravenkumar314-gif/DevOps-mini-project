"""
20-Page Anna University Format Interactive Project Report Generator for 3PigeonAI.

Generates:
1. Interactive HTML report with sidebar navigation, search, clickable internal
   cross-references, SVG architecture/workflow diagrams, and print styling.
2. Exact 20-page A4 Anna University format PDF with clickable Table of Contents,
   external links, embedded screenshots, and PyMuPDF outline bookmarks (TOC).
"""

import base64
import html
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

import fitz  # PyMuPDF
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor


EDGE_EXECUTABLE_CANDIDATES = [
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
]

DEFAULT_SCREENSHOT_DIR = Path("docs/report_screenshots")
DEFAULT_HTML_PATH = Path("docs/3PigeonAI_Project_Report_Interactive.html")
DEFAULT_PDF_PATH = Path("docs/3PigeonAI_Anna_University_Project_Report.pdf")
DEFAULT_DOCX_PATH = Path("docs/3PigeonAI_Anna_University_Project_Report.docx")


@dataclass
class TeamMember:
    name: str
    roll_number: str
    role: str = ""
    submitting: bool = False


@dataclass
class ReportMetadata:
    project_title: str = (
        "3PIGEONAI: AI-POWERED RESUME SCREENING, JOB MATCHING & AGENTIC RAG CAREER PLATFORM"
    )
    team_number: str = "Team 1"
    github_url: str = "https://github.com/Pragadeesh230306/DEVOPS"
    institution: str = "Madras Institute of Technology, Anna University, Chennai"
    department: str = "Department of Artificial Intelligence and Data Science"
    degree: str = "B.Tech — Artificial Intelligence and Data Science"
    course_code_title: str = "[To be filled — Course Code & Title]"
    semester_year: str = "[To be filled — Semester / Academic Year]"
    faculty_guide: str = "[To be filled — Faculty Guide Name & Designation]"
    hod_name: str = "[To be filled — Head of Department]"
    submission_month_year: str = "December 2026"
    members: list[TeamMember] = field(
        default_factory=lambda: [
            TeamMember("Pragadeeshwar R", "2024510037", "Team Lead, Full-Stack & DevOps", submitting=True),
            TeamMember("Praveenkumar BR", "2024510308", "Backend RAG & Matching Engine"),
            TeamMember("Priyan S", "2024510309", "Agentic Workflow & Testing"),
            TeamMember("Rithika GV", "2024510040", "Candidate Extraction & UI"),
            TeamMember("Naveena MS", "2024510303", "Database, QA & Documentation"),
        ]
    )


def _esc(val: str) -> str:
    return html.escape(str(val or ""))


def _img_data_uri(path: Path) -> Optional[str]:
    if not path.exists() or not path.is_file():
        return None
    suffix = path.suffix.lower().lstrip(".") or "png"
    mime = "image/jpeg" if suffix in {"jpg", "jpeg"} else f"image/{suffix}"
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def _screenshot_card(
    title: str,
    caption: str,
    image_path: Path,
    height_px: int = 235,
) -> str:
    uri = _img_data_uri(image_path)
    if uri:
        body = (
            f'<img src="{uri}" alt="{_esc(title)}" '
            f'style="width:100%;height:{height_px}px;object-fit:contain;border-radius:8px;background:#0b0a09;" />'
        )
    else:
        body = (
            f'<div class="shot-placeholder" style="height:{height_px}px;">'
            f'<div class="shot-ph-title">Live Screenshot Slot: {_esc(image_path.name)}</div>'
            f'<div class="shot-ph-sub">Capture from http://127.0.0.1:8501 and save to {_esc(str(image_path))}</div>'
            f'</div>'
        )
    return (
        f'<div class="figure-card">'
        f'<div class="figure-head">{_esc(title)}</div>'
        f'{body}'
        f'<div class="figure-cap">{_esc(caption)}</div>'
        f'</div>'
    )


def _svg_system_architecture() -> str:
    return """
<svg viewBox="0 0 760 310" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;border-radius:10px;background:#0e0c0a;border:1px solid #d97706;">
  <defs>
    <marker id="arr" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
      <path d="M0,0 L8,4 L0,8 Z" fill="#FFB340"/>
    </marker>
  </defs>
  <rect x="18" y="20" width="165" height="270" rx="10" fill="#1a1612" stroke="#FF8C00" stroke-width="1.6"/>
  <text x="100" y="45" fill="#FFB340" font-size="12" font-weight="700" text-anchor="middle">PRESENTATION TIER</text>
  <rect x="30" y="62" width="141" height="58" rx="7" fill="#261f17" stroke="#f59e0b"/>
  <text x="100" y="84" fill="#F5F5F7" font-size="11" font-weight="700" text-anchor="middle">Streamlit UI (:8501)</text>
  <text x="100" y="102" fill="#C7C7CC" font-size="9.5" text-anchor="middle">Obsidian &amp; Amber 3D Theme</text>
  <rect x="30" y="135" width="141" height="65" rx="7" fill="#261f17" stroke="#22C55E"/>
  <text x="100" y="156" fill="#7cf0d4" font-size="10.5" font-weight="700" text-anchor="middle">Career Co-Pilot</text>
  <text x="100" y="172" fill="#C7C7CC" font-size="9" text-anchor="middle">Upload · 3Pigeon Nest · Chat</text>
  <text x="100" y="186" fill="#C7C7CC" font-size="9" text-anchor="middle">ATS · Gaps · Rewrite · Prep</text>
  <rect x="30" y="212" width="141" height="65" rx="7" fill="#261f17" stroke="#FFB340"/>
  <text x="100" y="233" fill="#FFD580" font-size="10.5" font-weight="700" text-anchor="middle">Recruiter Platform</text>
  <text x="100" y="249" fill="#C7C7CC" font-size="9" text-anchor="middle">PDF Pool · JD Builder</text>
  <text x="100" y="263" fill="#C7C7CC" font-size="9" text-anchor="middle">Rankings · Filters · History</text>

  <rect x="218" y="20" width="305" height="270" rx="10" fill="#1a1612" stroke="#FF8C00" stroke-width="1.6"/>
  <text x="370" y="45" fill="#FFB340" font-size="12" font-weight="700" text-anchor="middle">APPLICATION &amp; AI SERVICES TIER</text>
  <rect x="234" y="60" width="273" height="82" rx="8" fill="#241c13" stroke="#FF8C00"/>
  <text x="370" y="80" fill="#F5F5F7" font-size="11" font-weight="700" text-anchor="middle">Python FastAPI Engine (:8000)</text>
  <text x="370" y="97" fill="#C7C7CC" font-size="9.5" text-anchor="middle">/documents/upload · /rag/query · /recruiter/*</text>
  <text x="370" y="113" fill="#FFB340" font-size="9.5" text-anchor="middle">LangGraph Multi-Agent Workflow + Matching Engine</text>
  <text x="370" y="129" fill="#C7C7CC" font-size="9" text-anchor="middle">PyMuPDF · CandidateExtractor · SentenceTransformer</text>

  <rect x="234" y="160" width="273" height="114" rx="8" fill="#1b231d" stroke="#22C55E"/>
  <text x="370" y="180" fill="#7cf0d4" font-size="11" font-weight="700" text-anchor="middle">Java 8 / Spring Boot 2.7 Service (:8080)</text>
  <text x="370" y="198" fill="#C7C7CC" font-size="9.5" text-anchor="middle">/api/v1/candidates · /api/v1/jobs · /api/v1/dashboard</text>
  <text x="370" y="214" fill="#C7C7CC" font-size="9.5" text-anchor="middle">Apache PDFBox · MatchingEngineService · JUnit 5</text>
  <text x="370" y="232" fill="#FFB340" font-size="9.5" text-anchor="middle">PythonAIBridgeService (RestTemplate → :8000)</text>
  <text x="370" y="250" fill="#C7C7CC" font-size="9" text-anchor="middle">Maven Build · JaCoCo Coverage · SonarQube Quality Gate</text>

  <rect x="558" y="20" width="184" height="270" rx="10" fill="#1a1612" stroke="#FF8C00" stroke-width="1.6"/>
  <text x="650" y="45" fill="#FFB340" font-size="12" font-weight="700" text-anchor="middle">DATA &amp; CI/CD TIER</text>
  <rect x="572" y="62" width="156" height="58" rx="7" fill="#261f17" stroke="#f59e0b"/>
  <text x="650" y="83" fill="#F5F5F7" font-size="10.5" font-weight="700" text-anchor="middle">ChromaDB Vector DB</text>
  <text x="650" y="100" fill="#C7C7CC" font-size="9" text-anchor="middle">resume_collection · jd_collection</text>
  <rect x="572" y="134" width="156" height="62" rx="7" fill="#261f17" stroke="#f59e0b"/>
  <text x="650" y="156" fill="#F5F5F7" font-size="10.5" font-weight="700" text-anchor="middle">SQLite (recruitment.db)</text>
  <text x="650" y="172" fill="#C7C7CC" font-size="9" text-anchor="middle">candidates · job_descriptions</text>
  <text x="650" y="185" fill="#C7C7CC" font-size="9" text-anchor="middle">screening_runs · applications</text>
  <rect x="572" y="210" width="156" height="66" rx="7" fill="#261f17" stroke="#38bdf8"/>
  <text x="650" y="232" fill="#7dd3fc" font-size="10.5" font-weight="700" text-anchor="middle">Jenkins · SonarQube</text>
  <text x="650" y="248" fill="#C7C7CC" font-size="9" text-anchor="middle">Git → Maven → JUnit</text>
  <text x="650" y="262" fill="#C7C7CC" font-size="9" text-anchor="middle">JFrog Artifactory Publish</text>

  <line x1="183" y1="100" x2="232" y2="100" stroke="#FFB340" stroke-width="2" marker-end="url(#arr)"/>
  <line x1="507" y1="92" x2="570" y2="92" stroke="#FFB340" stroke-width="2" marker-end="url(#arr)"/>
  <line x1="507" y1="130" x2="570" y2="155" stroke="#FFB340" stroke-width="2" marker-end="url(#arr)"/>
  <line x1="370" y1="160" x2="370" y2="144" stroke="#22C55E" stroke-width="2" marker-end="url(#arr)"/>
  <line x1="507" y1="242" x2="570" y2="242" stroke="#38bdf8" stroke-width="2" marker-end="url(#arr)"/>
</svg>
"""


def _svg_langgraph_diagram() -> str:
    return """
<svg viewBox="0 0 760 175" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;border-radius:10px;background:#0e0c0a;border:1px solid #d97706;">
  <defs>
    <marker id="arr2" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
      <path d="M0,0 L8,4 L0,8 Z" fill="#FFB340"/>
    </marker>
  </defs>
  <rect x="20" y="60" width="95" height="52" rx="8" fill="#261f17" stroke="#FF8C00" stroke-width="1.5"/>
  <text x="67" y="83" fill="#F5F5F7" font-size="11" font-weight="700" text-anchor="middle">Question</text>
  <text x="67" y="99" fill="#C7C7CC" font-size="9" text-anchor="middle">AgentState</text>

  <rect x="145" y="60" width="110" height="52" rx="8" fill="#261f17" stroke="#FFB340" stroke-width="1.5"/>
  <text x="200" y="83" fill="#FFD580" font-size="11" font-weight="700" text-anchor="middle">PlannerAgent</text>
  <text x="200" y="99" fill="#C7C7CC" font-size="9" text-anchor="middle">Deterministic Plan</text>

  <rect x="290" y="16" width="295" height="142" rx="10" fill="#181410" stroke="#22C55E" stroke-width="1.5"/>
  <text x="437" y="36" fill="#7cf0d4" font-size="11" font-weight="700" text-anchor="middle">Specialized Agent Execution Loop</text>
  <rect x="305" y="48" width="82" height="40" rx="6" fill="#241c13" stroke="#FF8C00"/>
  <text x="346" y="72" fill="#F5F5F7" font-size="10" font-weight="600" text-anchor="middle">ResumeAgent</text>
  <rect x="397" y="48" width="80" height="40" rx="6" fill="#241c13" stroke="#FF8C00"/>
  <text x="437" y="72" fill="#F5F5F7" font-size="10" font-weight="600" text-anchor="middle">JDAgent</text>
  <rect x="487" y="48" width="84" height="40" rx="6" fill="#241c13" stroke="#FF8C00"/>
  <text x="529" y="72" fill="#F5F5F7" font-size="10" font-weight="600" text-anchor="middle">ATSAgent</text>

  <rect x="305" y="102" width="82" height="40" rx="6" fill="#241c13" stroke="#FFB340"/>
  <text x="346" y="126" fill="#F5F5F7" font-size="10" font-weight="600" text-anchor="middle">SkillGapAgent</text>
  <rect x="397" y="102" width="80" height="40" rx="6" fill="#241c13" stroke="#FFB340"/>
  <text x="437" y="126" fill="#F5F5F7" font-size="10" font-weight="600" text-anchor="middle">RewriteAgent</text>
  <rect x="487" y="102" width="84" height="40" rx="6" fill="#241c13" stroke="#FFB340"/>
  <text x="529" y="126" fill="#F5F5F7" font-size="10" font-weight="600" text-anchor="middle">InterviewAgent</text>

  <rect x="618" y="60" width="122" height="52" rx="8" fill="#261f17" stroke="#22C55E" stroke-width="1.5"/>
  <text x="679" y="83" fill="#7cf0d4" font-size="11" font-weight="700" text-anchor="middle">SynthesizerAgent</text>
  <text x="679" y="99" fill="#C7C7CC" font-size="9" text-anchor="middle">Answer + Sources</text>

  <line x1="115" y1="86" x2="143" y2="86" stroke="#FFB340" stroke-width="2" marker-end="url(#arr2)"/>
  <line x1="255" y1="86" x2="288" y2="86" stroke="#FFB340" stroke-width="2" marker-end="url(#arr2)"/>
  <line x1="585" y1="86" x2="616" y2="86" stroke="#22C55E" stroke-width="2" marker-end="url(#arr2)"/>
</svg>
"""


def _svg_devops_pipeline() -> str:
    stages = [
        ("1. Git SCM", "Checkout Repo", "#FF8C00"),
        ("2. Maven", "Compile Java 8", "#FFB340"),
        ("3. JUnit 5", "Tests &amp; JaCoCo", "#22C55E"),
        ("4. SonarScanner", "Code Quality", "#38bdf8"),
        ("5. Quality Gate", "Pass / Abort", "#f59e0b"),
        ("6. Package", "Fat JAR Build", "#FFB340"),
        ("7. Artifactory", "Publish Artifact", "#22C55E"),
    ]
    parts = [
        '<svg viewBox="0 0 760 110" xmlns="http://www.w3.org/2000/svg" '
        'style="width:100%;height:auto;border-radius:10px;background:#0e0c0a;border:1px solid #d97706;">',
        '<defs><marker id="arr3" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto">'
        '<path d="M0,0 L7,3.5 L0,7 Z" fill="#FFB340"/></marker></defs>',
    ]
    x = 12
    for idx, (title, sub, color) in enumerate(stages):
        parts.append(
            f'<rect x="{x}" y="22" width="92" height="64" rx="8" fill="#1d1813" stroke="{color}" stroke-width="1.5"/>'
            f'<text x="{x+46}" y="48" fill="#F5F5F7" font-size="9.5" font-weight="700" text-anchor="middle">{title}</text>'
            f'<text x="{x+46}" y="66" fill="#C7C7CC" font-size="8.5" text-anchor="middle">{sub}</text>'
        )
        if idx < len(stages) - 1:
            parts.append(
                f'<line x1="{x+92}" y1="54" x2="{x+105}" y2="54" stroke="#FFB340" stroke-width="1.6" marker-end="url(#arr3)"/>'
            )
        x += 107
    parts.append("</svg>")
    return "".join(parts)


def _svg_benchmark_chart() -> str:
    bars = [
        ("Priyan S — AI & Python JD", 94.5, "#22C55E"),
        ("Dharun I S — AI & Python JD", 73.0, "#22C55E"),
        ("Pragadeeshwar R — AI & Python JD", 70.2, "#FFB340"),
        ("Priyan S — Natwest JD", 88.1, "#22C55E"),
        ("Priyan S — Software Dev (.NET)", 51.7, "#EF4444"),
        ("Pragadeeshwar R — Software Dev (.NET)", 49.0, "#EF4444"),
        ("Dharun I S — Software Dev (.NET)", 43.5, "#EF4444"),
    ]
    svg = [
        '<svg viewBox="0 0 760 245" xmlns="http://www.w3.org/2000/svg" '
        'style="width:100%;height:auto;border-radius:10px;background:#0e0c0a;border:1px solid #d97706;">'
    ]
    svg.append('<text x="20" y="24" fill="#FFB340" font-size="12" font-weight="700">Suitability Score Comparison Across Job Descriptions (Cutoff = 65/100)</text>')
    cutoff_x = 265 + 0.65 * 415
    svg.append(f'<line x1="{cutoff_x:.1f}" y1="36" x2="{cutoff_x:.1f}" y2="226" stroke="#F5F5F7" stroke-dasharray="4,3" stroke-width="1.3"/>')
    svg.append(f'<text x="{cutoff_x+4:.1f}" y="46" fill="#F5F5F7" font-size="9">Cutoff 65</text>')
    y = 54
    for label, score, color in bars:
        w = (score / 100.0) * 415.0
        svg.append(
            f'<text x="20" y="{y+14}" fill="#E2E8F0" font-size="10.2">{_esc(label)}</text>'
            f'<rect x="265" y="{y}" width="415" height="17" rx="4" fill="#1e1a15"/>'
            f'<rect x="265" y="{y}" width="{w:.1f}" height="17" rx="4" fill="{color}"/>'
            f'<text x="{271+w:.1f}" y="{y+13}" fill="{color}" font-size="10.2" font-weight="700">{score:.1f}</text>'
        )
        y += 25
    svg.append("</svg>")
    return "".join(svg)


def _page_shell(
    page_num: int,
    total_pages: int,
    page_id: str,
    header_title: str,
    body_html: str,
    is_cover: bool = False,
) -> str:
    if is_cover:
        return (
            f'<section id="{page_id}" class="report-page cover-page">'
            f'{body_html}'
            f'<div class="page-footer"><span>3PigeonAI · Anna University Project Report</span><span>Page {page_num} of {total_pages}</span></div>'
            f'</section>'
        )
    return (
        f'<section id="{page_id}" class="report-page">'
        f'<div class="page-header">'
        f'<span>3PIGEONAI — RESUME SCREENING, JOB MATCHING &amp; AGENTIC RAG PLATFORM</span>'
        f'<a class="toc-back" href="#page-4">↑ Contents</a>'
        f'</div>'
        f'<div class="chapter-kicker">{_esc(header_title)}</div>'
        f'<div class="page-body">{body_html}</div>'
        f'<div class="page-footer">'
        f'<span>Madras Institute of Technology, Anna University</span>'
        f'<span>Page {page_num} of {total_pages}</span>'
        f'</div>'
        f'</section>'
    )


def build_report_html(
    meta: Optional[ReportMetadata] = None,
    screenshot_dir: Path = DEFAULT_SCREENSHOT_DIR,
) -> tuple[str, list[tuple[int, str, int]]]:
    """Build the 20-page interactive HTML report and return (html_string, pdf_toc_entries)."""
    m = meta or ReportMetadata()
    total_pages = 20

    submitting = next((mem for mem in m.members if mem.submitting), m.members[0])

    # TOC entries: (level, title, page_number)
    toc_items = [
        (1, "Cover Page", 1),
        (1, "Bonafide Certificate & Submission Declaration", 2),
        (1, "Abstract & Problem Statement", 3),
        (1, "Table of Contents, Figures & Tables", 4),
        (1, "1. Aim & Application Objectives", 5),
        (1, "2. Tools & Technology Stack", 6),
        (1, "3. System Architecture & Multi-Layer Design", 7),
        (1, "4. Module 1: PDF Ingestion & Candidate Extraction", 8),
        (1, "5. Module 2: Agentic RAG Career Co-Pilot (LangGraph)", 9),
        (1, "6. Module 3: JD Builder & Matching Algorithm", 10),
        (1, "7. Module 4: Dashboard, Skill Filters & History", 11),
        (1, "8. Module 5: Java Spring Boot & Python Bridge", 12),
        (1, "9. Module 6: DevOps CI/CD Pipeline", 13),
        (1, "10. Testing & Verification Results", 14),
        (1, "11. Output Screenshots (Part 1: Co-Pilot & Intake)", 15),
        (1, "11. Output Screenshots (Part 2: JDs & Dashboard)", 16),
        (1, "11. Output Screenshots (Part 3: Search & History)", 17),
        (1, "12. Empirical Evaluation & Score Benchmarks", 18),
        (1, "13. Conclusion & Future Enhancements", 19),
        (1, "14. References & Repository Links", 20),
    ]

    submitting_badge = ' <span class="badge-amber">Submitting Member</span>'
    member_rows = "".join(
        f"<tr>"
        f"<td>{idx}</td>"
        f"<td><strong>{_esc(mem.name)}</strong>"
        f"{submitting_badge if mem.submitting else ''}</td>"
        f"<td><code>{_esc(mem.roll_number)}</code></td>"
        f"<td>{_esc(mem.role)}</td>"
        f"</tr>"
        for idx, mem in enumerate(m.members, start=1)
    )

    # Page 1: Cover Page
    p1 = f"""
<div class="cover-box">
  <div class="au-crest">ANNA UNIVERSITY · CHENNAI - 600 025</div>
  <div class="au-campus">{_esc(m.institution)}</div>
  <div class="au-dept">{_esc(m.department)}</div>
  <div class="cover-divider"></div>
  <div class="cover-badge">{_esc(m.team_number)} · PROJECT REPORT</div>
  <h1 class="cover-title">{_esc(m.project_title)}</h1>
  <p class="cover-sub">
    An End-to-End Agentic RAG Career Co-Pilot, AI-Powered Resume Screening &amp; Job Matching Platform
    with Java Spring Boot Microservice &amp; Automated Jenkins–SonarQube–Artifactory DevOps Pipeline
  </p>

  <div class="meta-card">
    <div class="meta-label">EVERY TEAM MEMBER NAME &amp; ROLL NUMBER</div>
    <table class="academic-table compact-table">
      <thead>
        <tr><th>#</th><th>Team Member Name</th><th>Roll Number</th><th>Contribution Role</th></tr>
      </thead>
      <tbody>{member_rows}</tbody>
    </table>
  </div>

  <div class="two-col-grid" style="margin-top:10px;grid-template-columns:0.85fr 1.15fr;">
    <div class="info-pill-box">
      <div class="meta-label">SUBMITTED BY (SUBMITTING MEMBER)</div>
      <div class="strong-line">{_esc(submitting.name)}</div>
      <div class="muted-line">Roll Number: <code>{_esc(submitting.roll_number)}</code></div>
    </div>
    <div class="info-pill-box">
      <div class="meta-label">GITHUB REPOSITORY LINK</div>
      <div class="strong-line" style="font-size:8.6pt;word-break:normal;"><a href="{_esc(m.github_url)}">{_esc(m.github_url)}</a></div>
      <div class="muted-line">Degree: {_esc(m.degree)}</div>
    </div>
  </div>

  <div class="cover-fill-box">
    <div><strong>Course / Subject:</strong> {_esc(m.course_code_title)}</div>
    <div><strong>Semester / Year:</strong> {_esc(m.semester_year)} &nbsp;|&nbsp; <strong>Date:</strong> {_esc(m.submission_month_year)}</div>
    <div><strong>Faculty Guide:</strong> {_esc(m.faculty_guide)}</div>
  </div>
</div>
"""

    # Page 2: Bonafide Certificate
    p2 = f"""
<h2 class="sec-h2 center-h">BONAFIDE CERTIFICATE</h2>
<p class="bonafide-text">
  Certified that this project report titled <strong>&ldquo;{_esc(m.project_title)}&rdquo;</strong>
  is the bonafide work of <strong>{_esc(submitting.name)} ({_esc(submitting.roll_number)})</strong>
  and team members <strong>Praveenkumar BR (2024510308)</strong>, <strong>Priyan S (2024510309)</strong>,
  <strong>Rithika GV (2024510040)</strong>, and <strong>Naveena MS (2024510303)</strong> of
  <em>{_esc(m.degree)}</em>, {_esc(m.institution)}, who carried out the project work under supervision.
</p>

<div class="meta-card" style="margin-top:14px;">
  <div class="meta-label">SUBMISSION &amp; REPOSITORY DECLARATION</div>
  <table class="academic-table">
    <tbody>
      <tr><th>Submitting Member Name &amp; Roll No.</th><td><strong>{_esc(submitting.name)}</strong> — <code>{_esc(submitting.roll_number)}</code></td></tr>
      <tr><th>Team Roster</th><td>Pragadeeshwar R (2024510037), Praveenkumar BR (2024510308), Priyan S (2024510309), Rithika GV (2024510040), Naveena MS (2024510303)</td></tr>
      <tr><th>GitHub Repository</th><td><a href="{_esc(m.github_url)}">{_esc(m.github_url)}</a></td></tr>
      <tr><th>Course / Subject</th><td>{_esc(m.course_code_title)}</td></tr>
      <tr><th>Semester / Academic Year</th><td>{_esc(m.semester_year)}</td></tr>
    </tbody>
  </table>
</div>

<div class="sig-grid">
  <div class="sig-box">
    <div class="sig-line"></div>
    <strong>SUPERVISOR / FACULTY GUIDE</strong>
    <div class="muted-line">{_esc(m.faculty_guide)}</div>
  </div>
  <div class="sig-box">
    <div class="sig-line"></div>
    <strong>HEAD OF THE DEPARTMENT</strong>
    <div class="muted-line">{_esc(m.hod_name)}</div>
  </div>
</div>

<div class="sig-grid" style="margin-top:26px;">
  <div class="sig-box">
    <div class="sig-line"></div>
    <strong>INTERNAL EXAMINER</strong>
    <div class="muted-line">Viva-Voce Examination Date: [________]</div>
  </div>
  <div class="sig-box">
    <div class="sig-line"></div>
    <strong>EXTERNAL EXAMINER</strong>
    <div class="muted-line">Anna University Examination</div>
  </div>
</div>

<h3 class="sec-h3" style="margin-top:22px;">ACKNOWLEDGEMENT</h3>
<p class="body-p">
  We express our sincere gratitude to the Management, Dean, and Head of the {_esc(m.department)} at
  {_esc(m.institution)} for providing the infrastructure and academic encouragement required to design,
  develop, test, and package <strong>3PigeonAI</strong> along with its enterprise DevOps CI/CD pipeline.
  We also thank our faculty guide and peers for their continuous technical feedback during testing and evaluation.
</p>
"""

    # Page 3: Abstract & Problem Statement
    p3 = """
<h2 class="sec-h2 center-h">ABSTRACT</h2>
<p class="body-p">
  Modern recruitment teams receive hundreds to thousands of candidate resumes in PDF and DOCX formats for
  diverse technical job openings. Manually reviewing resumes, extracting qualifications, verifying required skills,
  and ranking applicants is slow, inconsistent, and error-prone. Conversely, job seekers need personalized,
  evidence-grounded feedback on how well their resumes align with target job descriptions.
</p>
<p class="body-p">
  <strong>3PigeonAI</strong> solves both challenges in a unified, non-destructive architecture combining three
  cooperating layers: (1) an <strong>Agentic RAG Career Co-Pilot</strong> orchestrated via LangGraph
  (Planner, Resume, Job Description, ATS, Skill Gap, Rewrite, Interview, and Synthesizer agents) backed by
  ChromaDB vector search and SentenceTransformer (<code>all-MiniLM-L6-v2</code>) embeddings; (2) a
  <strong>Team 1 AI-Powered Resume Screening and Job Matching Platform</strong> supporting multi-PDF candidate
  intake, structured extraction of skills, qualifications, experience, and certifications, recruiter job
  description creation, hybrid semantic-plus-skill ranking, a Shortlisted/Rejected dashboard, skill-based
  filtering, and persistent SQLite application history; and (3) a <strong>Java 8 / Spring Boot 2.7 service</strong>
  integrated with an automated <strong>Git, Maven, JUnit 5, JaCoCo, SonarQube, SonarScanner, JFrog Artifactory,
  and Jenkins</strong> DevOps CI/CD pipeline.
</p>

<h2 class="sec-h2" style="margin-top:16px;">PROBLEM STATEMENT</h2>
<div class="callout-card">
  <strong>Team 1 — AI-Powered Resume Screening and Job Matching Platform:</strong>
  A recruitment company receives thousands of resumes for different job openings. Manually reviewing resumes
  and identifying suitable candidates is time-consuming. Develop an AI-assisted recruitment platform that
  automatically extracts candidate information, matches skills with job requirements, ranks candidates, and
  provides recruiters with suitable candidate recommendations, supported by an automated Java/Spring Boot DevOps
  quality and artifact-publishing pipeline.
</div>

<h3 class="sec-h3">CORE CHALLENGES ADDRESSED</h3>
<ul class="clean-list">
  <li><strong>Multi-Column PDF Extraction Variance:</strong> Real student and industry PDFs place contact headers, skills, and education across split columns; collapsing whitespace breaks section boundaries.</li>
  <li><strong>Explainable Scoring vs. Black-Box LLM Latency:</strong> Evaluating large batches of resumes solely via remote LLMs is slow and non-deterministic; a hybrid deterministic + SentenceTransformer vector scorer runs in milliseconds with transparent per-factor breakdowns.</li>
  <li><strong>Preserving Existing Co-Pilot Features:</strong> Career Co-Pilot endpoints and the Obsidian &amp; Amber 3D UI remain untouched while exposing the new Recruiter Platform and Spring Boot DevOps gateway cleanly.</li>
</ul>
"""

    # Page 4: Interactive Table of Contents
    toc_rows = "".join(
        f'<tr>'
        f'<td><a class="toc-link" href="#page-{pg}">{_esc(title)}</a></td>'
        f'<td class="toc-pg"><a class="toc-link" href="#page-{pg}">{pg}</a></td>'
        f'</tr>'
        for _, title, pg in toc_items
    )
    p4 = f"""
<h2 class="sec-h2 center-h">TABLE OF CONTENTS</h2>
<p class="muted-line" style="text-align:center;margin-bottom:8px;">
  Interactive Navigation: Click any section title or page number to jump directly to that page.
</p>
<table class="toc-table">
  <thead><tr><th>Section Title</th><th class="toc-pg">Page</th></tr></thead>
  <tbody>{toc_rows}</tbody>
</table>

<div class="two-col-grid" style="margin-top:12px;">
  <div class="info-pill-box">
    <div class="meta-label">LIST OF FIGURES</div>
    <ul class="mini-list">
      <li><a href="#page-7">Fig 3.1: Multi-Tier System Architecture</a> (p. 7)</li>
      <li><a href="#page-9">Fig 5.1: LangGraph Agent Orchestration</a> (p. 9)</li>
      <li><a href="#page-13">Fig 9.1: Jenkins CI/CD Pipeline Flow</a> (p. 13)</li>
      <li><a href="#page-15">Fig 11.1–11.6: Live UI Output Screenshots</a> (p. 15–17)</li>
      <li><a href="#page-18">Fig 12.1: Suitability Score Benchmarks</a> (p. 18)</li>
    </ul>
  </div>
  <div class="info-pill-box">
    <div class="meta-label">LIST OF ABBREVIATIONS</div>
    <ul class="mini-list">
      <li><strong>ATS</strong> — Applicant Tracking System</li>
      <li><strong>RAG</strong> — Retrieval-Augmented Generation</li>
      <li><strong>JD</strong> — Job Description</li>
      <li><strong>CI/CD</strong> — Continuous Integration / Deployment</li>
      <li><strong>LLM</strong> — Large Language Model</li>
    </ul>
  </div>
</div>
"""

    # Page 5: Aim & Objectives
    p5 = """
<h2 class="sec-h2">1. AIM &amp; APPLICATION OBJECTIVES</h2>
<div class="callout-card">
  <strong>AIM:</strong> To design and implement <strong>3PigeonAI</strong>, an AI-powered Resume Screening, Job
  Matching, and Agentic RAG Career Platform that automates PDF candidate parsing, structured skill/qualification/experience/certification
  extraction, semantic and rule-based resume-to-job ranking, shortlisted/rejected recruiter dashboards, skill-based
  search, and persistent application history—paired with a Java/Spring Boot service and automated Jenkins, SonarQube,
  and Artifactory CI/CD pipeline while preserving all existing Career Co-Pilot features and UI.
</div>

<h3 class="sec-h3">1.1 APPLICATION REQUIREMENTS COVERAGE</h3>
<table class="academic-table">
  <thead><tr><th>#</th><th>Requirement</th><th>Implemented Capability</th></tr></thead>
  <tbody>
    <tr><td>1</td><td>Upload resumes in PDF format</td><td>Batch PDF intake via <code>/recruiter/candidates/upload</code> &amp; Spring Boot PDFBox</td></tr>
    <tr><td>2</td><td>Extract skills, qualifications, experience &amp; certs</td><td><code>CandidateExtractor</code> &amp; <code>CandidateExtractionService</code></td></tr>
    <tr><td>3</td><td>Create job descriptions with required skills</td><td>Structured JD builder form + PDF/DOCX JD auto-parser</td></tr>
    <tr><td>4</td><td>Resume-to-job matching algorithm</td><td>Hybrid weighted skill + SentenceTransformer cosine + fit scorer</td></tr>
    <tr><td>5</td><td>Suitability scores &amp; candidate rankings</td><td>0–100 score, component breakdown, Rank #1..N, bullet charts</td></tr>
    <tr><td>6</td><td>Shortlisted &amp; rejected dashboard</td><td>KPI metrics, Shortlisted/Rejected tabs, manual override, AI review</td></tr>
    <tr><td>7</td><td>Search candidates using skill-based filters</td><td><code>ALL</code>/<code>ANY</code> skill chips, keyword search, min exp/score</td></tr>
    <tr><td>8</td><td>History of applications &amp; matching results</td><td>SQLite <code>screening_runs</code> + <code>applications</code> + CSV export</td></tr>
  </tbody>
</table>

<h3 class="sec-h3">1.2 DEVOPS OBJECTIVES</h3>
<p class="body-p">
  Every test case and service build is governed by a reproducible DevOps toolchain using <strong>Git</strong>,
  <strong>Maven</strong>, <strong>JUnit 5</strong>, <strong>JaCoCo</strong>, <strong>SonarQube / SonarScanner</strong>,
  <strong>JFrog Artifactory</strong>, and <strong>Jenkins</strong> to enforce code quality gates and publish
  versioned executable JAR artifacts automatically.
</p>
"""

    # Page 6: Tools & Technology Stack
    p6 = """
<h2 class="sec-h2">2. TOOLS &amp; TECHNOLOGY STACK</h2>
<p class="body-p">
  The platform combines Python's AI/NLP ecosystem with Java's enterprise Spring Boot and DevOps toolchain. All
  versions below are taken directly from <code>requirements.txt</code> and <code>pom.xml</code>.
</p>

<table class="academic-table">
  <thead><tr><th>Category</th><th>Tool / Framework</th><th>Version / Spec</th><th>Role in 3PigeonAI</th></tr></thead>
  <tbody>
    <tr><td>Web Backend (AI)</td><td>FastAPI &amp; Uvicorn</td><td>0.116.1 / 0.35.0</td><td>REST APIs for RAG, documents &amp; recruiter platform</td></tr>
    <tr><td>Frontend UI</td><td>Streamlit</td><td>1.49.0</td><td>Obsidian &amp; Amber 3D Motion-Driven interactive UI</td></tr>
    <tr><td>Agentic Orchestration</td><td>LangGraph</td><td>Latest</td><td>Stateful multi-agent Career Co-Pilot workflow</td></tr>
    <tr><td>Embeddings &amp; Vector DB</td><td>SentenceTransformers &amp; ChromaDB</td><td>3.4.1 (MiniLM-L6-v2)</td><td>384-d semantic vectors &amp; cosine similarity</td></tr>
    <tr><td>Document Parsing</td><td>PyMuPDF &amp; python-docx</td><td>1.26.4 / 1.2.0</td><td>PDF &amp; DOCX text extraction preserving line layout</td></tr>
    <tr><td>Relational Storage</td><td>SQLite3</td><td>Python Stdlib</td><td>Persistent <code>data/recruitment.db</code> history store</td></tr>
    <tr><td>Enterprise Service</td><td>Java &amp; Spring Boot</td><td>JDK 1.8 / Boot 2.7.18</td><td>REST API gateway, PDFBox parser &amp; Python bridge</td></tr>
    <tr><td>PDF Parsing (Java)</td><td>Apache PDFBox</td><td>2.0.31</td><td>In-JVM candidate PDF validation &amp; extraction</td></tr>
    <tr><td>Build &amp; Testing</td><td>Apache Maven &amp; JUnit 5</td><td>Surefire + JaCoCo 0.8.11</td><td>Automated test execution &amp; XML coverage reports</td></tr>
    <tr><td>Code Quality</td><td>SonarQube &amp; SonarScanner</td><td>Plugin 3.11.0.3922</td><td>Static analysis, bug/smell detection &amp; Quality Gate</td></tr>
    <tr><td>Artifact Registry</td><td>JFrog Artifactory</td><td>OSS / Maven Deploy</td><td>Publishes release &amp; snapshot <code>.jar</code> artifacts</td></tr>
    <tr><td>CI/CD &amp; VCS</td><td>Jenkins &amp; Git</td><td>Declarative Pipeline</td><td>Checkout, test, Sonar scan, package &amp; publish</td></tr>
  </tbody>
</table>

<div class="two-col-grid" style="margin-top:10px;">
  <div class="info-pill-box">
    <div class="meta-label">LLM PROVIDERS SUPPORTED</div>
    <p class="body-p" style="margin:4px 0 0;"><code>FreeLLMAPIProvider</code> (OpenAI-compatible), <code>GeminiProvider</code>, and <code>OllamaProvider</code> configured via <code>LLMService</code>.</p>
  </div>
  <div class="info-pill-box">
    <div class="meta-label">ZERO-REGRESSION UI GUARANTEE</div>
    <p class="body-p" style="margin:4px 0 0;">Original Career Co-Pilot cards, 3D Hero emblem, 3Pigeon Nest stage, and bullet charts remain untouched on default load.</p>
  </div>
</div>
"""

    # Page 7: System Architecture
    p7 = f"""
<h2 class="sec-h2">3. SYSTEM ARCHITECTURE &amp; MULTI-LAYER DESIGN</h2>
<p class="body-p">
  3PigeonAI uses a layered microservice-compatible architecture so the existing single-resume RAG Career Co-Pilot
  and the multi-candidate Recruiter Screening Platform share embeddings and parsers without interfering with
  one another's data state.
</p>

{_svg_system_architecture()}

<h3 class="sec-h3" style="margin-top:12px;">3.1 ISOLATION OF SINGLE-CANDIDATE VS. POOL STORAGE</h3>
<table class="academic-table">
  <thead><tr><th>Workflow Mode</th><th>Storage Mechanism</th><th>Behavior &amp; Purpose</th></tr></thead>
  <tbody>
    <tr><td>Career Co-Pilot (Old UI)</td><td>ChromaDB <code>resume_collection</code> &amp; <code>jd_collection</code></td><td>Resets active collection on upload so LangGraph agents analyze the exact active resume vs. JD.</td></tr>
    <tr><td>Recruiter Platform (New)</td><td>SQLite <code>data/recruitment.db</code> + SHA-256 deduplication</td><td>Persists all uploaded candidates, JDs, embeddings, screening runs, and application history across sessions.</td></tr>
    <tr><td>Spring Boot DevOps Layer</td><td><code>RecruitmentService</code> + <code>PythonAIBridgeService</code></td><td>Provides standalone Java/JUnit-tested APIs on port <code>8080</code> and bridges RAG queries to port <code>8000</code>.</td></tr>
  </tbody>
</table>
"""

    # Page 8: Module 1
    p8 = """
<h2 class="sec-h2">4. MODULE 1: PDF INGESTION &amp; CANDIDATE EXTRACTION</h2>
<p class="body-p">
  Implemented in <code>backend/services/candidate_extractor.py</code>, <code>backend/services/recruiter_service.py</code>,
  and mirrored in Java via <code>CandidateExtractionService.java</code> using Apache PDFBox.
</p>

<h3 class="sec-h3">4.1 MULTI-COLUMN PDF LINE PRESERVATION</h3>
<p class="body-p">
  Standard single-line text cleaning collapses newlines, erasing section boundaries in two-column resumes.
  Our extractor preserves line breaks from PyMuPDF (<code>fitz</code>) / PDFBox before splitting sections such as
  <code>CONTACT</code>, <code>SKILLS</code>, <code>EDUCATION</code>, <code>EXPERIENCE</code>, <code>PROJECTS</code>, and <code>CERTIFICATIONS</code>.
</p>

<h3 class="sec-h3">4.2 STRUCTURED FIELD EXTRACTION RULES</h3>
<table class="academic-table">
  <thead><tr><th>Extracted Field</th><th>Extraction Strategy &amp; Edge-Case Guards</th></tr></thead>
  <tbody>
    <tr><td><strong>Candidate Name</strong></td><td>Scores top standalone alphabetic lines; excludes skill tokens (<code>Python, C++, C</code>), headers, digits, emails, and boosts filename stem overlap.</td></tr>
    <tr><td><strong>Skills (Normalized)</strong></td><td>Strips category labels (e.g., <code>Languages:</code>), splits parenthetical groups like <code>Linux (Ubuntu)</code>, maps aliases (<code>postgres → PostgreSQL</code>, <code>k8s → Kubernetes</code>), and applies word-boundary regexes.</td></tr>
    <tr><td><strong>Qualifications</strong></td><td>Parses degree entries (<code>B.Tech</code>, <code>M.Tech</code>, <code>B.Sc</code>, <code>Diploma</code>, <code>CGPA</code>) from Education sections with full-text fallback.</td></tr>
    <tr><td><strong>Experience &amp; Years</strong></td><td>Extracts internships, roles, and <code>[Project]</code> highlights; computes <code>experience_years</code> strictly from experience/summary durations (never counting Education dates like <code>2024–2028</code>).</td></tr>
    <tr><td><strong>Certifications</strong></td><td>Captures items from Certifications sections plus verified issuer keywords (AWS, IBM, Coursera, OpenAI Academy, Oracle, NPTEL).</td></tr>
  </tbody>
</table>
"""

    # Page 9: Module 2
    p9 = f"""
<h2 class="sec-h2">5. MODULE 2: AGENTIC RAG CAREER CO-PILOT (LANGGRAPH)</h2>
<p class="body-p">
  The preserved Career Co-Pilot pipeline uses a compiled LangGraph <code>StateGraph</code> (<code>agents/graph.py</code>)
  sharing an immutable-schema <code>AgentState</code> across eight specialized agents.
</p>

{_svg_langgraph_diagram()}

<h3 class="sec-h3" style="margin-top:12px;">5.1 AGENT RESPONSIBILITIES</h3>
<table class="academic-table">
  <thead><tr><th>Agent</th><th>File</th><th>Responsibility in Graph</th></tr></thead>
  <tbody>
    <tr><td><code>PlannerAgent</code></td><td><code>agents/planner_agent.py</code></td><td>Detects user intent via regex rules and outputs dependency-ordered <code>execution_plan</code>.</td></tr>
    <tr><td><code>ResumeAgent</code></td><td><code>agents/resume_agent.py</code></td><td>Queries ChromaDB <code>resume_collection</code> for candidate-focused RAG answers.</td></tr>
    <tr><td><code>JDAgent</code></td><td><code>agents/jd_agent.py</code></td><td>Queries ChromaDB <code>jd_collection</code> and populates <code>jd_context</code>.</td></tr>
    <tr><td><code>ATSAgent</code></td><td><code>agents/ats_agent.py</code></td><td>Evaluates resume vs. JD, producing <code>NN/100</code> ATS score rendered as a bullet chart.</td></tr>
    <tr><td><code>SkillGapAgent</code></td><td><code>agents/skill_gap_agent.py</code></td><td>Separates missing technical skills, tools, experience, and learning priorities.</td></tr>
    <tr><td><code>RewriteAgent</code></td><td><code>agents/rewrite_agent.py</code></td><td>Tailors resume wording using ATS + Skill Gap outputs without inventing facts.</td></tr>
    <tr><td><code>InterviewAgent</code></td><td><code>agents/interview_agent.py</code></td><td>Generates targeted interview questions grounded in resume projects and skill gaps.</td></tr>
    <tr><td><code>SynthesizerAgent</code></td><td><code>agents/synthesizer_agent.py</code></td><td>Combines all executed agent outputs and deduplicated chunk citations into one response.</td></tr>
  </tbody>
</table>
"""

    # Page 10: Module 3
    p10 = """
<h2 class="sec-h2">6. MODULE 3: JD BUILDER &amp; RESUME-TO-JOB MATCHING</h2>
<p class="body-p">
  Recruiters can create structured job openings directly via form input (<code>POST /recruiter/jobs</code>) with
  required skills, preferred skills, minimum experience, qualifications, certifications, and shortlist cutoff
  score, or upload an existing JD PDF/DOCX (<code>POST /recruiter/jobs/upload</code>) for automatic requirement extraction.
</p>

<h3 class="sec-h3">6.1 HYBRID SUITABILITY SCORING ALGORITHM</h3>
<div class="callout-card" style="text-align:center;font-size:10.5pt;">
  <strong>Suitability Score (0–100)</strong> =
  <code>0.45 × SkillScore</code> + <code>0.30 × SemanticScore</code> + <code>0.12 × ExperienceScore</code> +
  <code>0.08 × QualificationScore</code> + <code>0.05 × CertificationScore</code>
</div>

<table class="academic-table">
  <thead><tr><th>Factor (Weight)</th><th>Computation Logic</th></tr></thead>
  <tbody>
    <tr><td><strong>Required &amp; Preferred Skills (45%)</strong></td><td>Canonical exact/alias matches score <code>1.0</code>; related tech-family matches (e.g., <code>SQL ↔ PostgreSQL</code>, <code>AWS ↔ Cloud</code>) earn <code>0.55</code> credit; preferred skills add up to <code>+10</code> bonus points.</td></tr>
    <tr><td><strong>Semantic Similarity (30%)</strong></td><td>Cosine similarity between stored 384-d <code>all-MiniLM-L6-v2</code> resume &amp; JD embeddings calibrated from <code>[0.15, 0.72]</code> onto <code>[0, 100]</code>.</td></tr>
    <tr><td><strong>Experience Fit (12%)</strong></td><td>Awards <code>100</code> when <code>cand_exp ≥ min_exp</code>; scales proportionally for partial experience; evaluates project depth when <code>min_exp = 0</code>.</td></tr>
    <tr><td><strong>Qualifications (8%)</strong></td><td>Compares degree hierarchy (<code>Diploma &lt; Bachelor &lt; Master &lt; PhD</code>) plus domain token overlap.</td></tr>
    <tr><td><strong>Certifications (5%)</strong></td><td>Matches preferred certifications or awards baseline credit for verified industry credentials.</td></tr>
  </tbody>
</table>

<h3 class="sec-h3">6.2 RANKING &amp; SHORTLIST CLASSIFICATION</h3>
<p class="body-p">
  Candidates are sorted descending by <code>(suitability_score, skill_score, semantic_score)</code> and assigned
  deterministic ranks <code>#1..#N</code>. Candidates meeting <code>suitability_score ≥ cutoff_score</code> are classified
  as <strong>Shortlisted</strong>; all others are marked <strong>Rejected</strong> with explicit matched/missing skill gaps.
</p>
"""

    # Page 11: Module 4
    p11 = """
<h2 class="sec-h2">7. MODULE 4: DASHBOARD, SKILL FILTERS &amp; HISTORY</h2>

<h3 class="sec-h3">7.1 SHORTLISTED &amp; REJECTED RECRUITER DASHBOARD</h3>
<p class="body-p">
  The dashboard (<code>GET /recruiter/dashboard</code>) renders four KPI cards (Total Screened, Shortlisted,
  Rejected, Top/Average Score) and three tabs (<strong>Shortlisted</strong>, <strong>Rejected</strong>,
  <strong>All Ranked</strong>). Each candidate card renders an Obsidian &amp; Amber <code>.bullet-chart</code>
  comparing their suitability score against the job cutoff, matched/missing skill chips, manual Shortlist/Reject
  override controls (<code>PATCH /recruiter/applications/{id}/status</code>), and optional AI Deep Review.
</p>

<h3 class="sec-h3">7.2 SKILL-BASED SEARCH &amp; WORD-BOUNDARY FILTERING</h3>
<p class="body-p">
  Recruiters filter the entire pool (<code>GET /recruiter/candidates</code>) using multi-select skill chips,
  <code>Match ALL</code> vs. <code>Match ANY</code> logic, full-resume keyword queries (<code>q</code>), minimum experience,
  job context, status, and minimum score. Word-boundary matching prevents single-letter skills such as
  <code>C</code> or <code>R</code> from falsely matching unrelated tokens like <code>PyTorch</code> or <code>Docker</code>.
</p>

<h3 class="sec-h3">7.3 SQLITE PERSISTENCE SCHEMA (<code>data/recruitment.db</code>)</h3>
<table class="academic-table">
  <thead><tr><th>Table</th><th>Key Columns</th><th>Purpose</th></tr></thead>
  <tbody>
    <tr><td><code>candidates</code></td><td><code>id, file_hash (UNIQUE), candidate_name, skills_json, qualifications_json, experience_json, certifications_json, embedding_json</code></td><td>Deduplicated candidate resumes &amp; extracted profiles</td></tr>
    <tr><td><code>job_descriptions</code></td><td><code>id, title, required_skills_json, preferred_skills_json, min_experience_years, cutoff_score, embedding_json</code></td><td>Created and PDF-imported job openings</td></tr>
    <tr><td><code>screening_runs</code></td><td><code>id, job_id, cutoff_score, total_candidates, shortlisted_count, rejected_count, average_score, top_score</code></td><td>Immutable audit summary of each screening batch</td></tr>
    <tr><td><code>applications</code></td><td><code>id, run_id, job_id, candidate_id, rank, suitability_score, status, matched_skills_json, missing_skills_json, manual_override</code></td><td>Historical job applications, scores &amp; CSV export</td></tr>
  </tbody>
</table>
"""

    # Page 12: Module 5
    p12 = """
<h2 class="sec-h2">8. MODULE 5: JAVA SPRING BOOT SERVICE &amp; PYTHON BRIDGE</h2>
<p class="body-p">
  To satisfy enterprise Java/Spring Boot DevOps requirements while preserving the existing Python AI application,
  a standalone <strong>Spring Boot 2.7.18</strong> service (Java 8 compatible) resides at the repository root under
  <code>src/main/java/com/pigeonai/recruitment/</code>.
</p>

<h3 class="sec-h3">8.1 SPRING BOOT REST ENDPOINTS (PORT 8080)</h3>
<table class="academic-table">
  <thead><tr><th>Method &amp; Path</th><th>Controller</th><th>Function</th></tr></thead>
  <tbody>
    <tr><td><code>GET /api/v1/health</code></td><td><code>HealthController</code></td><td>Reports Spring Boot health &amp; Python FastAPI (<code>:8000</code>) bridge status</td></tr>
    <tr><td><code>POST /api/v1/ai/query</code></td><td><code>HealthController</code></td><td>Forwards Career Co-Pilot RAG queries to FastAPI <code>/rag/query</code></td></tr>
    <tr><td><code>POST /api/v1/candidates/upload</code></td><td><code>RecruitmentController</code></td><td>Parses uploaded PDFs via Apache PDFBox &amp; extracts candidate profiles</td></tr>
    <tr><td><code>GET /api/v1/candidates</code></td><td><code>RecruitmentController</code></td><td>Skill-based search (<code>skills</code>, <code>matchMode</code>, <code>q</code>, <code>minExperience</code>)</td></tr>
    <tr><td><code>POST /api/v1/jobs</code></td><td><code>RecruitmentController</code></td><td>Validated job creation using <code>javax.validation</code> constraints</td></tr>
    <tr><td><code>POST /api/v1/jobs/{id}/screen</code></td><td><code>RecruitmentController</code></td><td>Executes <code>MatchingEngineService</code> &amp; records history</td></tr>
    <tr><td><code>GET /api/v1/dashboard</code></td><td><code>RecruitmentController</code></td><td>Returns Shortlisted, Rejected &amp; ranked candidate summary</td></tr>
    <tr><td><code>PATCH /api/v1/applications/{id}/status</code></td><td><code>RecruitmentController</code></td><td>Manual recruiter status override (<code>Shortlisted</code> / <code>Rejected</code>)</td></tr>
    <tr><td><code>GET /api/v1/history</code></td><td><code>RecruitmentController</code></td><td>Retrieves job application &amp; matching audit history</td></tr>
  </tbody>
</table>

<p class="body-p" style="margin-top:8px;">
  Error handling is centralized via <code>@RestControllerAdvice</code> (<code>GlobalExceptionHandler</code>), returning
  clean HTTP 400 responses for invalid non-PDF uploads or invalid job requests and HTTP 404 for unknown IDs.
</p>
"""

    # Page 13: Module 6 (DevOps)
    p13 = f"""
<h2 class="sec-h2">9. MODULE 6: DEVOPS CI/CD PIPELINE</h2>
<p class="body-p">
  All build, quality analysis, packaging, and artifact publication stages are codified in <code>Jenkinsfile</code>,
  <code>pom.xml</code>, <code>sonar-project.properties</code>, <code>devops/artifactory/settings.xml</code>, and
  <code>devops/docker-compose.devops.yml</code>.
</p>

{_svg_devops_pipeline()}

<h3 class="sec-h3" style="margin-top:12px;">9.1 DEVOPS ARTIFACT &amp; QUALITY CONFIGURATION</h3>
<table class="academic-table">
  <thead><tr><th>DevOps Tool</th><th>Configuration File</th><th>Configured Behavior</th></tr></thead>
  <tbody>
    <tr><td><strong>Git</strong></td><td><code>.gitignore</code></td><td>Tracks source, tests &amp; pipeline scripts; excludes <code>target/</code>, <code>.sonar/</code>, <code>.pigeon/</code>, <code>.env</code>.</td></tr>
    <tr><td><strong>Maven</strong></td><td><code>pom.xml</code></td><td>Compiles Java 1.8, configures Surefire, JaCoCo 0.8.11, Sonar plugin, and Spring Boot fat JAR packaging.</td></tr>
    <tr><td><strong>JUnit 5</strong></td><td><code>src/test/java/.../*Test.java</code></td><td>Executes unit + <code>@SpringBootTest</code> <code>MockMvc</code> suites; writes XML reports to <code>target/surefire-reports</code>.</td></tr>
    <tr><td><strong>SonarQube &amp; SonarScanner</strong></td><td><code>sonar-project.properties</code></td><td>Maps sources, tests, binaries, Surefire XML &amp; JaCoCo <code>jacoco.xml</code>; enforced via <code>waitForQualityGate</code>.</td></tr>
    <tr><td><strong>JFrog Artifactory</strong></td><td><code>devops/artifactory/settings.xml</code></td><td>Publishes packaged JAR via <code>mvn deploy</code> to <code>libs-release-local</code> / <code>libs-snapshot-local</code> using CI credentials.</td></tr>
    <tr><td><strong>Jenkins</strong></td><td><code>Jenkinsfile</code></td><td>Cross-platform (<code>sh</code>/<code>bat</code>) 7-stage pipeline with JUnit archiving and artifact fingerprinting.</td></tr>
  </tbody>
</table>
"""

    # Page 14: Testing & Verification Results
    p14 = """
<h2 class="sec-h2">10. TESTING &amp; VERIFICATION RESULTS</h2>
<p class="body-p">
  Comprehensive verification covers both the live Python FastAPI + Streamlit platform and the Java 8 / Spring Boot
  JUnit 5 test suites.
</p>

<table class="academic-table">
  <thead><tr><th>Suite / Verification Check</th><th>Scope &amp; Assertions</th><th>Status</th></tr></thead>
  <tbody>
    <tr><td><strong>FastAPI E2E Suite</strong> (<code>TestClient</code>)</td><td>Verified existing <code>/health</code>, <code>/documents/upload</code>, <code>/rag/query</code>, <code>/jd/upload</code> routes; uploaded real PDFs; verified non-PDF HTTP 400 rejection; verified matching differentiation (AI JD vs. .NET JD), dashboard override, skill search (<code>ALL</code>/<code>ANY</code>/<code>KVPY</code>), and history.</td><td><span class="badge-green">PASSED</span></td></tr>
    <tr><td><strong>Streamlit UI Navigation</strong> (<code>AppTest</code>)</td><td>Rendered default <em>Chat &amp; Analyze</em> view plus all 5 Recruiter Platform views with live backend and zero exceptions.</td><td><span class="badge-green">PASSED</span></td></tr>
    <tr><td><strong>LangGraph Orchestration</strong> (<code>test_phase3_graph.py</code>)</td><td>Verified deterministic execution order across all 6 mocked agents + Synthesizer.</td><td><span class="badge-green">PASSED</span></td></tr>
    <tr><td><strong>Java 8 Static &amp; Core Compile</strong> (<code>javac 1.8</code>)</td><td>Verified XML validity of <code>pom.xml</code>/<code>settings.xml</code>, Java 8 compatibility across all 21 <code>.java</code> files, and compilation of model/exception classes.</td><td><span class="badge-green">PASSED</span></td></tr>
    <tr><td><strong>JUnit 5 Suites</strong> (4 Test Classes)</td><td><code>CandidateExtractionServiceTest</code>, <code>MatchingEngineServiceTest</code>, <code>RecruitmentServiceTest</code>, <code>RecruitmentControllerTest</code> authored for all 8 requirements.</td><td><span class="badge-amber">Run via Maven / Jenkins</span></td></tr>
  </tbody>
</table>

<div class="callout-card" style="margin-top:10px;">
  <strong>Environment Note:</strong> On the local Windows development host, <code>mvn</code>, <code>sonar-scanner</code>,
  <code>jenkins</code>, and <code>artifactory</code> binaries were not installed locally; therefore full
  <code>mvn clean test package</code>, <code>mvn sonar:sonar</code>, and <code>mvn deploy</code> execution runs inside
  the configured Maven/Jenkins CI environment.
</div>
"""

    # Pages 15-17: Output Screenshots
    p15 = f"""
<h2 class="sec-h2">11. OUTPUT SCREENSHOTS — CO-PILOT &amp; CANDIDATE INTAKE</h2>
<p class="body-p">
  The screenshots below show the live running <strong>3PigeonAI</strong> interface on <code>http://127.0.0.1:8501</code>
  preserving the Obsidian &amp; Amber 3D Motion-Driven theme.
</p>
{_screenshot_card(
    "Figure 11.1 — Career Co-Pilot Workspace (Chat & Analyze)",
    "Original 3PigeonAI view preserved intact: 3D animated Hero emblem, Resume/JD upload cards, 3Pigeon Nest stage, Quick Analysis grid, and Ask 3Pigeon chat.",
    screenshot_dir / "01_chat_analyze.png",
    height_px=245,
)}
{_screenshot_card(
    "Figure 11.2 — Candidate PDF Upload & Extracted Profiles",
    "Batch PDF intake with automated extraction of skills, qualifications, experience years, and certifications stored in SQLite.",
    screenshot_dir / "02_candidate_resumes.png",
    height_px=245,
)}
"""

    p16 = f"""
<h2 class="sec-h2">11. OUTPUT SCREENSHOTS — JOB DESCRIPTIONS &amp; DASHBOARD</h2>
{_screenshot_card(
    "Figure 11.3 — Recruiter Job Description Builder & Active Openings",
    "Allows recruiters to create job descriptions with required/preferred skills, min experience, and cutoff score, or auto-extract from JD PDFs.",
    screenshot_dir / "03_job_descriptions.png",
    height_px=265,
)}
{_screenshot_card(
    "Figure 11.4 — Shortlisted & Rejected Screening Dashboard",
    "KPI metrics, bullet-chart suitability visualizations, rank badges (#1..#N), matched/missing skill chips, manual overrides, and Shortlisted/Rejected tabs.",
    screenshot_dir / "04_screening_dashboard.png",
    height_px=265,
)}
"""

    p17 = f"""
<h2 class="sec-h2">11. OUTPUT SCREENSHOTS — SKILL SEARCH &amp; HISTORY</h2>
{_screenshot_card(
    "Figure 11.5 — Skill-Based Candidate Search & Filters",
    "Dynamic skill multi-select filters (Match ALL vs. Match ANY), keyword search across full resume text, minimum experience, and score/status filters.",
    screenshot_dir / "05_skill_search.png",
    height_px=265,
)}
{_screenshot_card(
    "Figure 11.6 — Persistent Application & Matching Results History",
    "Chronological log of screening runs, candidate scores, statuses, recommendations, and one-click CSV export.",
    screenshot_dir / "06_application_history.png",
    height_px=265,
)}
"""

    # Page 18: Empirical Evaluation
    p18 = f"""
<h2 class="sec-h2">12. EMPIRICAL EVALUATION &amp; SCORE BENCHMARKS</h2>
<p class="body-p">
  Live screening was executed against the workspace candidate pool (<code>Pragadeeshwar R</code>,
  <code>Priyan S</code>, <code>Dharun I S</code>) across distinct job profiles to validate ranking accuracy and
  domain discrimination.
</p>

{_svg_benchmark_chart()}

<h3 class="sec-h3" style="margin-top:12px;">12.1 OBSERVED SCREENING METRICS</h3>
<table class="academic-table">
  <thead><tr><th>Job Opening</th><th>Top Ranked Candidate</th><th>Top Score</th><th>Avg Score</th><th>Shortlisted / Total</th></tr></thead>
  <tbody>
    <tr><td><strong>AI &amp; Python Data Engineer</strong> (Cutoff 65)</td><td>Priyan S</td><td>94.5 / 100</td><td>82.0</td><td>4 / 4 Shortlisted</td></tr>
    <tr><td><strong>Natwest JD</strong> (Cutoff 65)</td><td>Priyan S</td><td>88.1 / 100</td><td>84.6</td><td>4 / 4 Shortlisted</td></tr>
    <tr><td><strong>Software Developer (.NET/C#)</strong> (Cutoff 65)</td><td>Priyan S (43.5–51.7)</td><td>51.7 / 100</td><td>47.5</td><td>0 / 4 (All Rejected)</td></tr>
  </tbody>
</table>
<p class="body-p">
  When AI/Python undergrad resumes were screened against a 2–4 year Microsoft <code>.NET / C# / WCF / Silverlight</code>
  job description, the matching algorithm accurately rejected all non-.NET candidates (scores 43.5–51.7) while
  shortlisting them strongly (70.2–94.5) on the aligned AI &amp; Python role.
</p>
"""

    # Page 19: Conclusion
    p19 = """
<h2 class="sec-h2">13. CONCLUSION &amp; FUTURE ENHANCEMENTS</h2>

<h3 class="sec-h3">13.1 CONCLUSION</h3>
<p class="body-p">
  The <strong>3PigeonAI</strong> platform successfully unifies an Agentic RAG Career Co-Pilot and an automated
  AI-Powered Resume Screening and Job Matching Platform within a single cohesive 3D Obsidian &amp; Amber
  user interface, backed by an enterprise-ready Java/Spring Boot and Jenkins DevOps pipeline.
</p>
<p class="body-p">
  Without altering or breaking any existing single-resume LangGraph Career Co-Pilot features, the system delivers
  all eight recruitment platform capabilities: batch PDF resume upload, structured extraction of candidate skills,
  qualifications, experience, and certifications, recruiter job description creation, hybrid skill-plus-semantic
  matching and ranking, a Shortlisted/Rejected dashboard with manual overrides, precision word-boundary skill
  filtering, and persistent SQLite application history with CSV export. Concurrently, the Spring Boot 2.7.18
  service, JUnit 5 test suite, JaCoCo coverage, SonarQube Quality Gate rules, Artifactory deployment configuration,
  and Jenkins declarative pipeline establish rigorous automated quality control and artifact delivery.
</p>

<h3 class="sec-h3">13.2 FUTURE ENHANCEMENTS</h3>
<ul class="clean-list">
  <li><strong>Asynchronous Batch Queue:</strong> Introduce Celery/Redis or RabbitMQ workers for screening 10,000+ simultaneous PDF uploads with real-time progress streaming.</li>
  <li><strong>PostgreSQL &amp; Role-Based Access Control:</strong> Migrate SQLite persistence to managed PostgreSQL with OAuth2/JWT recruiter vs. candidate portals.</li>
  <li><strong>Automated Interview Scheduling:</strong> Integrate calendar invites and automated coding assessments directly for Shortlisted top-ranked candidates.</li>
  <li><strong>Kubernetes Helm Deployment:</strong> Extend the Jenkins pipeline to push Docker images and deploy FastAPI, Streamlit, and Spring Boot services to Kubernetes.</li>
</ul>
"""

    # Page 20: References & Links
    p20 = f"""
<h2 class="sec-h2">14. REFERENCES &amp; PROJECT LINKS</h2>
<ol class="ref-list">
  <li>Reimers, N., &amp; Gurevych, I. (2019). <em>Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks</em>. EMNLP-IJCNLP.</li>
  <li>Lewis, P., et al. (2020). <em>Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks</em>. Advances in Neural Information Processing Systems (NeurIPS).</li>
  <li>LangChain &amp; LangGraph Documentation — Multi-Agent Stateful Graph Workflows. <a href="https://langchain-ai.github.io/langgraph/">https://langchain-ai.github.io/langgraph/</a></li>
  <li>FastAPI Framework Documentation — High-Performance Python REST APIs. <a href="https://fastapi.tiangolo.com/">https://fastapi.tiangolo.com/</a></li>
  <li>Streamlit Documentation — Interactive Data &amp; AI Web Applications. <a href="https://docs.streamlit.io/">https://docs.streamlit.io/</a></li>
  <li>Spring Boot 2.7 Reference Documentation — Enterprise Java Microservices. <a href="https://spring.io/projects/spring-boot">https://spring.io/projects/spring-boot</a></li>
  <li>Apache PDFBox &amp; Apache Maven Documentation. <a href="https://pdfbox.apache.org/">https://pdfbox.apache.org/</a></li>
  <li>SonarQube Quality Gate, JaCoCo &amp; Jenkins Declarative Pipeline Documentation. <a href="https://www.jenkins.io/doc/">https://www.jenkins.io/doc/</a></li>
</ol>

<div class="meta-card" style="margin-top:16px;">
  <div class="meta-label">PROJECT REPOSITORY &amp; SERVICE ENDPOINTS</div>
  <table class="academic-table">
    <tbody>
      <tr><th>GitHub Repository</th><td><a href="{_esc(m.github_url)}">{_esc(m.github_url)}</a></td></tr>
      <tr><th>Submitting Member</th><td>{_esc(submitting.name)} (<code>{_esc(submitting.roll_number)}</code>)</td></tr>
      <tr><th>Streamlit Web UI</th><td><code>http://127.0.0.1:8501</code></td></tr>
      <tr><th>FastAPI AI &amp; Recruiter API</th><td><code>http://127.0.0.1:8000/docs</code></td></tr>
      <tr><th>Spring Boot Gateway API</th><td><code>http://127.0.0.1:8080/api/v1/health</code></td></tr>
      <tr><th>Jenkins Pipeline &amp; Sonar Config</th><td><code>Jenkinsfile</code>, <code>pom.xml</code>, <code>sonar-project.properties</code></td></tr>
    </tbody>
  </table>
</div>
"""

    pages_content = [
        ("Cover Page", p1, True),
        ("Bonafide Certificate & Declaration", p2, False),
        ("Abstract & Problem Statement", p3, False),
        ("Table of Contents", p4, False),
        ("Chapter 1 · Aim & Objectives", p5, False),
        ("Chapter 2 · Tools & Technology Stack", p6, False),
        ("Chapter 3 · System Architecture", p7, False),
        ("Chapter 4 · Module 1: Extraction Engine", p8, False),
        ("Chapter 5 · Module 2: Agentic RAG", p9, False),
        ("Chapter 6 · Module 3: Matching Algorithm", p10, False),
        ("Chapter 7 · Module 4: Dashboard & Search", p11, False),
        ("Chapter 8 · Module 5: Spring Boot Service", p12, False),
        ("Chapter 9 · Module 6: DevOps CI/CD", p13, False),
        ("Chapter 10 · Testing & Verification", p14, False),
        ("Chapter 11 · Output Screenshots (Part 1)", p15, False),
        ("Chapter 11 · Output Screenshots (Part 2)", p16, False),
        ("Chapter 11 · Output Screenshots (Part 3)", p17, False),
        ("Chapter 12 · Empirical Benchmarks", p18, False),
        ("Chapter 13 · Conclusion", p19, False),
        ("Chapter 14 · References & Links", p20, False),
    ]

    pages_html = "\n".join(
        _page_shell(idx, total_pages, f"page-{idx}", hdr, body, is_cover=cov)
        for idx, (hdr, body, cov) in enumerate(pages_content, start=1)
    )

    sidebar_nav_links = "".join(
        f'<a class="nav-pill" href="#page-{pg}" data-target="page-{pg}">'
        f'<span class="pg-tag">{pg:02d}</span><span>{_esc(title)}</span></a>'
        for _, title, pg in toc_items
    )

    full_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>3PigeonAI — Anna University Project Report (20 Pages)</title>
<style>
@page {{
  size: A4;
  margin: 0;
}}
:root {{
  --amber: #FF8C00;
  --amber-light: #FFB340;
  --amber-dark: #B45309;
  --ink: #111827;
  --muted: #4B5563;
  --border: #E5E7EB;
  --bg-soft: #FFFBEB;
}}
* {{
  box-sizing: border-box;
}}
body {{
  margin: 0;
  font-family: "Segoe UI", "Inter", Arial, sans-serif;
  color: var(--ink);
  background: #0b0a09;
}}

/* Interactive Web Viewer Shell (hidden in print/PDF) */
.interactive-topbar {{
  position: fixed;
  top: 0; left: 0; right: 0;
  height: 54px;
  background: rgba(15, 13, 11, 0.96);
  border-bottom: 1px solid rgba(255, 179, 64, 0.3);
  color: #F5F5F7;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
  z-index: 1000;
  backdrop-filter: blur(12px);
}}
.interactive-brand {{
  font-weight: 800;
  font-size: 0.98rem;
  color: #FFB340;
}}
.interactive-controls {{
  display: flex;
  gap: 10px;
  align-items: center;
}}
.interactive-controls input {{
  background: #1b1713;
  border: 1px solid rgba(255, 179, 64, 0.35);
  color: #F5F5F7;
  border-radius: 8px;
  padding: 6px 10px;
  font-size: 0.82rem;
  width: 210px;
}}
.ui-btn {{
  background: linear-gradient(135deg, #FF8C00, #CC7000);
  color: #fff;
  border: none;
  border-radius: 8px;
  padding: 7px 14px;
  font-size: 0.82rem;
  font-weight: 700;
  cursor: pointer;
  text-decoration: none;
}}
.interactive-sidebar {{
  position: fixed;
  top: 54px; left: 0; bottom: 0;
  width: 265px;
  overflow-y: auto;
  background: #12100e;
  border-right: 1px solid rgba(255, 179, 64, 0.2);
  padding: 12px 10px;
  z-index: 900;
}}
.nav-pill {{
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 7px 10px;
  margin-bottom: 4px;
  border-radius: 8px;
  color: #D1D5DB;
  text-decoration: none;
  font-size: 0.78rem;
  border: 1px solid transparent;
}}
.nav-pill:hover, .nav-pill.active {{
  background: rgba(255, 140, 0, 0.22);
  border-color: rgba(255, 179, 64, 0.35);
  color: #fff;
}}
.pg-tag {{
  background: rgba(255, 140, 0, 0.3);
  color: #FFD580;
  border-radius: 5px;
  padding: 1px 6px;
  font-weight: 700;
  font-size: 0.72rem;
}}
.pages-stage {{
  margin-left: 265px;
  padding: 74px 24px 40px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 22px;
}}

/* Exact A4 Report Page */
.report-page {{
  width: 210mm;
  height: 296.5mm;
  background: #ffffff;
  padding: 16mm 18mm 16mm 22mm;
  position: relative;
  overflow: hidden;
  page-break-after: always;
  break-after: page;
  box-shadow: 0 18px 50px rgba(0, 0, 0, 0.45);
}}
.report-page:last-child {{
  page-break-after: auto;
  break-after: auto;
}}
.page-header {{
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 7.8pt;
  color: #6B7280;
  border-bottom: 1.5px solid var(--amber);
  padding-bottom: 4px;
  margin-bottom: 6px;
  font-weight: 600;
  letter-spacing: 0.4px;
}}
.toc-back {{
  color: var(--amber-dark);
  text-decoration: none;
  font-weight: 700;
}}
.chapter-kicker {{
  font-size: 8.5pt;
  text-transform: uppercase;
  letter-spacing: 1px;
  color: var(--amber-dark);
  font-weight: 700;
  margin-bottom: 4px;
}}
.page-body {{
  font-size: 9.8pt;
  line-height: 1.46;
}}
.page-footer {{
  position: absolute;
  left: 22mm;
  right: 18mm;
  bottom: 10mm;
  border-top: 1px solid #D1D5DB;
  padding-top: 4px;
  display: flex;
  justify-content: space-between;
  font-size: 8.2pt;
  color: #6B7280;
}}

/* Cover Page Styling */
.cover-box {{
  border: 2px solid #1F2937;
  outline: 4px solid var(--amber);
  outline-offset: -8px;
  padding: 16px 18px;
  height: 256mm;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}}
.au-crest {{
  text-align: center;
  font-size: 13pt;
  font-weight: 800;
  letter-spacing: 1.2px;
  color: #111827;
}}
.au-campus {{
  text-align: center;
  font-size: 10.5pt;
  font-weight: 700;
  color: var(--amber-dark);
  margin-top: 2px;
}}
.au-dept {{
  text-align: center;
  font-size: 9.5pt;
  font-weight: 600;
  color: #374151;
}}
.cover-divider {{
  width: 90px;
  height: 3px;
  background: var(--amber);
  margin: 8px auto;
}}
.cover-badge {{
  text-align: center;
  font-size: 9pt;
  font-weight: 800;
  letter-spacing: 1.5px;
  color: #fff;
  background: #161412;
  border: 1px solid var(--amber);
  display: inline-block;
  margin: 0 auto;
  padding: 4px 14px;
  border-radius: 999px;
}}
.cover-title {{
  text-align: center;
  font-size: 15.5pt;
  line-height: 1.28;
  font-weight: 800;
  color: #111827;
  margin: 8px 0 4px;
}}
.cover-sub {{
  text-align: center;
  font-size: 9.2pt;
  color: #4B5563;
  margin: 0 0 8px;
}}
.cover-fill-box {{
  background: #F9FAFB;
  border: 1px dashed #9CA3AF;
  border-radius: 8px;
  padding: 8px 12px;
  font-size: 8.8pt;
  line-height: 1.55;
}}

/* Typography & Components */
.sec-h2 {{
  font-size: 13pt;
  font-weight: 800;
  color: #111827;
  border-left: 4px solid var(--amber);
  padding-left: 8px;
  margin: 4px 0 8px;
}}
.center-h {{
  border-left: none;
  text-align: center;
  padding-left: 0;
  border-bottom: 2px solid var(--amber);
  padding-bottom: 4px;
}}
.sec-h3 {{
  font-size: 10.5pt;
  font-weight: 700;
  color: var(--amber-dark);
  margin: 10px 0 5px;
}}
.body-p {{
  margin: 0 0 8px;
  text-align: justify;
}}
.bonafide-text {{
  margin: 14px 0;
  line-height: 1.75;
  text-align: justify;
  font-size: 10.4pt;
}}
.callout-card {{
  background: var(--bg-soft);
  border: 1px solid #F59E0B;
  border-left: 4px solid var(--amber);
  border-radius: 6px;
  padding: 9px 12px;
  margin: 6px 0 10px;
  font-size: 9.4pt;
}}
.meta-card {{
  border: 1px solid #D1D5DB;
  border-radius: 8px;
  padding: 8px 10px;
  background: #FAFAFA;
}}
.meta-label {{
  font-size: 7.5pt;
  font-weight: 800;
  letter-spacing: 0.9px;
  color: var(--amber-dark);
  margin-bottom: 4px;
}}
.two-col-grid {{
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
}}
.info-pill-box {{
  border: 1px solid #E5E7EB;
  border-radius: 8px;
  padding: 8px 10px;
  background: #F9FAFB;
}}
.strong-line {{
  font-size: 9.5pt;
  font-weight: 700;
  word-break: break-word;
}}
.muted-line {{
  font-size: 8.4pt;
  color: #4B5563;
}}
.academic-table {{
  width: 100%;
  border-collapse: collapse;
  margin: 4px 0 8px;
  font-size: 8.7pt;
}}
.academic-table th, .academic-table td {{
  border: 1px solid #D1D5DB;
  padding: 5px 7px;
  text-align: left;
  vertical-align: top;
}}
.academic-table th {{
  background: #161412;
  color: #FFD580;
  font-weight: 700;
}}
.compact-table th, .compact-table td {{
  padding: 4px 6px;
  font-size: 8.3pt;
}}
.toc-table {{
  width: 100%;
  border-collapse: collapse;
  font-size: 9pt;
}}
.toc-table th, .toc-table td {{
  border-bottom: 1px dotted #CBD5E1;
  padding: 4.5px 6px;
}}
.toc-pg {{
  text-align: right;
  width: 50px;
  font-weight: 700;
}}
.toc-link {{
  color: #111827;
  text-decoration: none;
}}
.toc-link:hover {{
  color: var(--amber-dark);
}}
.sig-grid {{
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 32px;
  margin-top: 34px;
}}
.sig-box {{
  text-align: center;
  font-size: 8.8pt;
}}
.sig-line {{
  border-top: 1px solid #111827;
  margin-bottom: 6px;
}}
.badge-amber {{
  display: inline-block;
  background: #FEF3C7;
  color: #92400E;
  border: 1px solid #F59E0B;
  border-radius: 999px;
  padding: 1px 7px;
  font-size: 7.4pt;
  font-weight: 700;
}}
.badge-green {{
  display: inline-block;
  background: #DCFCE7;
  color: #166534;
  border: 1px solid #22C55E;
  border-radius: 999px;
  padding: 1px 7px;
  font-size: 7.6pt;
  font-weight: 700;
}}
.clean-list, .mini-list, .ref-list {{
  margin: 4px 0 8px;
  padding-left: 18px;
}}
.clean-list li, .ref-list li {{
  margin-bottom: 5px;
}}
.mini-list li {{
  font-size: 8.2pt;
  margin-bottom: 3px;
}}
code {{
  font-family: Consolas, "Courier New", monospace;
  font-size: 8.3pt;
  background: #F3F4F6;
  padding: 1px 4px;
  border-radius: 3px;
}}
a {{
  color: #B45309;
}}

/* Figures / Screenshots */
.figure-card {{
  border: 1px solid #D1D5DB;
  border-radius: 8px;
  padding: 8px;
  margin-bottom: 10px;
  background: #F9FAFB;
}}
.figure-head {{
  font-size: 9pt;
  font-weight: 700;
  color: #111827;
  margin-bottom: 5px;
}}
.figure-cap {{
  font-size: 8.2pt;
  color: #4B5563;
  margin-top: 5px;
}}
.shot-placeholder {{
  border: 1.5px dashed #F59E0B;
  border-radius: 8px;
  background: #161412;
  color: #FFD580;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  padding: 12px;
}}
.shot-ph-title {{
  font-weight: 700;
  font-size: 9.5pt;
}}
.shot-ph-sub {{
  font-size: 8pt;
  color: #C7C7CC;
  margin-top: 4px;
}}

@media print {{
  body {{
    background: #ffffff;
  }}
  .interactive-topbar, .interactive-sidebar {{
    display: none !important;
  }}
  .pages-stage {{
    margin-left: 0;
    padding: 0;
    gap: 0;
  }}
  .report-page {{
    box-shadow: none;
    margin: 0;
  }}
}}
</style>
</head>
<body>
<div class="interactive-topbar">
  <div class="interactive-brand">🕊️ 3PigeonAI · Interactive Anna University Project Report (20 Pages)</div>
  <div class="interactive-controls">
    <input id="searchBox" type="text" placeholder="Filter sections by keyword..." oninput="filterNav()" />
    <a class="ui-btn" href="{_esc(m.github_url)}" target="_blank">GitHub Repo</a>
    <button class="ui-btn" onclick="window.print()">Print / Save PDF</button>
  </div>
</div>

<aside class="interactive-sidebar" id="sidebarNav">
  {sidebar_nav_links}
</aside>

<main class="pages-stage">
  {pages_html}
</main>

<script>
function filterNav() {{
  const q = document.getElementById('searchBox').value.toLowerCase();
  document.querySelectorAll('#sidebarNav .nav-pill').forEach(el => {{
    el.style.display = el.textContent.toLowerCase().includes(q) ? 'flex' : 'none';
  }});
}}
</script>
</body>
</html>
"""
    return full_html, toc_items


def _find_browser_executable() -> Path:
    for cand in EDGE_EXECUTABLE_CANDIDATES:
        if cand.exists():
            return cand
    raise FileNotFoundError(
        "Microsoft Edge or Google Chrome executable was not found for headless PDF generation."
    )


def generate_project_report_docx(
    meta: Optional[ReportMetadata] = None,
    docx_path: Path = DEFAULT_DOCX_PATH,
    screenshot_dir: Path = DEFAULT_SCREENSHOT_DIR,
) -> str:
    """Generate an editable Anna University format Word (.docx) version of the report."""
    m = meta or ReportMetadata()
    submitting = next((mem for mem in m.members if mem.submitting), m.members[0])
    docx_path.parent.mkdir(parents=True, exist_ok=True)

    doc = Document()
    for sec in doc.sections:
        sec.top_margin = Inches(0.85)
        sec.bottom_margin = Inches(0.85)
        sec.left_margin = Inches(1.0)
        sec.right_margin = Inches(0.85)

    def add_centered(text: str, size: int = 12, bold: bool = False, color: tuple[int, int, int] | None = None):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(text)
        run.font.size = Pt(size)
        run.bold = bold
        if color:
            run.font.color.rgb = RGBColor(*color)
        return p

    # Cover Page
    add_centered("ANNA UNIVERSITY · CHENNAI - 600 025", size=16, bold=True)
    add_centered(m.institution, size=12, bold=True, color=(180, 83, 9))
    add_centered(m.department, size=11, bold=True)
    doc.add_paragraph()
    add_centered(f"{m.team_number} · PROJECT REPORT", size=11, bold=True, color=(180, 83, 9))
    add_centered(m.project_title, size=15, bold=True)
    doc.add_paragraph()

    doc.add_heading("Team Members & Roll Numbers", level=2)
    table = doc.add_table(rows=1, cols=4)
    table.style = "Table Grid"
    hdr = table.rows[0].cells
    hdr[0].text = "#"
    hdr[1].text = "Team Member Name"
    hdr[2].text = "Roll Number"
    hdr[3].text = "Role"
    for idx, mem in enumerate(m.members, start=1):
        row = table.add_row().cells
        row[0].text = str(idx)
        row[1].text = f"{mem.name} (Submitting Member)" if mem.submitting else mem.name
        row[2].text = mem.roll_number
        row[3].text = mem.role

    doc.add_paragraph()
    doc.add_paragraph(f"Submitting Member: {submitting.name} ({submitting.roll_number})")
    doc.add_paragraph(f"GitHub Repository: {m.github_url}")
    doc.add_paragraph(f"Course / Subject: {m.course_code_title}")
    doc.add_paragraph(f"Semester / Academic Year: {m.semester_year}")
    doc.add_paragraph(f"Faculty Guide: {m.faculty_guide}")
    doc.add_paragraph(f"Head of Department: {m.hod_name}")
    doc.add_paragraph(f"Submission Date: {m.submission_month_year}")
    doc.add_page_break()

    # Bonafide Certificate
    doc.add_heading("BONAFIDE CERTIFICATE", level=1)
    doc.add_paragraph(
        f'Certified that this project report titled "{m.project_title}" is the bonafide work of '
        f"{submitting.name} ({submitting.roll_number}) and team members Praveenkumar BR (2024510308), "
        f"Priyan S (2024510309), Rithika GV (2024510040), and Naveena MS (2024510303) of {m.degree}, "
        f"{m.institution}."
    )
    doc.add_paragraph(f"\nSupervisor / Faculty Guide: {m.faculty_guide}")
    doc.add_paragraph(f"Head of the Department: {m.hod_name}")
    doc.add_page_break()

    # Required Sections
    sections_content = [
        (
            "AIM",
            "To design and implement 3PigeonAI, an AI-powered Resume Screening, Job Matching, and Agentic RAG "
            "Career Platform that automates PDF candidate parsing, structured extraction of skills, qualifications, "
            "experience, and certifications, hybrid semantic-plus-skill ranking, shortlisted/rejected recruiter "
            "dashboards, skill-based filtering, and persistent application history—paired with a Java/Spring Boot "
            "service and automated Jenkins, SonarQube, and Artifactory CI/CD pipeline while preserving all existing "
            "Career Co-Pilot features and UI.",
        ),
        (
            "TOOLS & TECHNOLOGY STACK",
            "Python 3.11, FastAPI 0.116.1, Uvicorn 0.35.0, Streamlit 1.49.0 (Obsidian & Amber 3D UI), LangGraph, "
            "ChromaDB, SentenceTransformers (all-MiniLM-L6-v2), PyMuPDF 1.26.4, python-docx 1.2.0, SQLite3, "
            "Java 8 (OpenJDK 1.8), Spring Boot 2.7.18, Apache PDFBox 2.0.31, Apache Maven, JUnit 5, JaCoCo 0.8.11, "
            "SonarQube & SonarScanner, JFrog Artifactory, Jenkins Declarative Pipeline, Git.",
        ),
        (
            "MODULES",
            "1. Module 1 — PDF Ingestion & Candidate Extraction (CandidateExtractor, CandidateExtractionService)\n"
            "2. Module 2 — Agentic RAG Career Co-Pilot (LangGraph Planner, Resume, JD, ATS, SkillGap, Rewrite, Interview, Synthesizer)\n"
            "3. Module 3 — Job Description Builder & Hybrid Resume-to-Job Matching Algorithm (45% Skills + 30% Semantic + 12% Experience + 8% Qualifications + 5% Certifications)\n"
            "4. Module 4 — Shortlisted/Rejected Dashboard, Skill Search (ALL/ANY), and SQLite Application History + CSV Export\n"
            "5. Module 5 — Java Spring Boot 2.7 Service & Python AI Bridge (/api/v1/*)\n"
            "6. Module 6 — DevOps CI/CD Pipeline (Git, Maven, JUnit 5, JaCoCo, SonarQube Quality Gate, Artifactory Publish, Jenkinsfile)",
        ),
        (
            "OUTPUT SCREENSHOTS",
            "Live UI screenshots cover Career Co-Pilot (Chat & Analyze), Candidate Resumes (PDF upload & extraction), "
            "Job Descriptions, Screening Dashboard (Shortlisted/Rejected & bullet charts), Skill Search, and Application History.",
        ),
    ]

    for heading, text in sections_content:
        doc.add_heading(heading, level=1)
        doc.add_paragraph(text)

    shot_files = [
        ("Figure 1 — Chat & Analyze", screenshot_dir / "01_chat_analyze.png"),
        ("Figure 2 — Candidate Resumes", screenshot_dir / "02_candidate_resumes.png"),
        ("Figure 3 — Job Descriptions", screenshot_dir / "03_job_descriptions.png"),
        ("Figure 4 — Screening Dashboard", screenshot_dir / "04_screening_dashboard.png"),
        ("Figure 5 — Skill Search", screenshot_dir / "05_skill_search.png"),
        ("Figure 6 — Application History", screenshot_dir / "06_application_history.png"),
    ]
    for cap, spath in shot_files:
        if spath.exists():
            doc.add_paragraph(cap)
            doc.add_picture(str(spath), width=Inches(6.2))
        else:
            doc.add_paragraph(f"{cap}: [Insert screenshot from {spath}]")

    doc.add_heading("CONCLUSION", level=1)
    doc.add_paragraph(
        "3PigeonAI unifies an Agentic RAG Career Co-Pilot and an AI-Powered Resume Screening and Job Matching "
        "Platform inside a consistent Obsidian & Amber 3D interface while preserving all existing capabilities. "
        "Combined with the Java 8 / Spring Boot 2.7 service, JUnit 5 test suites, SonarQube quality checks, "
        "Artifactory artifact publishing, and Jenkins pipeline, the platform satisfies both recruitment automation "
        "and enterprise DevOps engineering requirements."
    )

    doc.save(str(docx_path))
    return str(docx_path)


def generate_project_report(
    meta: Optional[ReportMetadata] = None,
    html_path: Path = DEFAULT_HTML_PATH,
    pdf_path: Path = DEFAULT_PDF_PATH,
    docx_path: Path = DEFAULT_DOCX_PATH,
    screenshot_dir: Path = DEFAULT_SCREENSHOT_DIR,
) -> dict:
    """Generate the Interactive HTML, 20-page Anna University PDF, and editable DOCX report."""
    html_path.parent.mkdir(parents=True, exist_ok=True)
    pdf_path.parent.mkdir(parents=True, exist_ok=True)

    html_content, toc_items = build_report_html(meta=meta, screenshot_dir=screenshot_dir)
    html_path.write_text(html_content, encoding="utf-8")

    browser_exe = _find_browser_executable()
    raw_pdf = pdf_path.with_suffix(".raw.pdf")
    cmd = [
        str(browser_exe),
        "--headless",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={raw_pdf.resolve()}",
        html_path.resolve().as_uri(),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    doc = fitz.open(raw_pdf)
    page_count = len(doc)
    # Attach interactive PDF Outline / Bookmarks matching the 20 pages
    valid_toc = [
        [level, title, min(page_num, page_count)]
        for level, title, page_num in toc_items
    ]
    doc.set_toc(valid_toc)
    doc.save(str(pdf_path), garbage=4, deflate=True)
    doc.close()
    raw_pdf.unlink(missing_ok=True)

    docx_saved = generate_project_report_docx(meta=meta, docx_path=docx_path, screenshot_dir=screenshot_dir)

    return {
        "html_path": str(html_path),
        "pdf_path": str(pdf_path),
        "docx_path": docx_saved,
        "page_count": page_count,
    }
