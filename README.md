# 3PigeonAI — AI-Powered Resume Screening, Job Matching & Agentic RAG Platform

**Team 1** · Madras Institute of Technology, Anna University, Chennai  
**Repository:** https://github.com/Pragadeesh230306/DEVOPS

## Team Members
| # | Name | Roll Number | Notes |
|---|------|-------------|-------|
| 1 | Pragadeeshwar R | `2024510037` | Submitting Member |
| 2 | Pravenkumar BR | `2024510309` | Team Member |
| 3 | Priyan S | `2024510308` | Team Member |
| 4 | Rithika GV | `2024510040` | Team Member |
| 5 | Naveena MS | `2024510303` | Team Member |

---

## Key Capabilities

### 1. Career Co-Pilot (Agentic RAG — LangGraph)
- Single-resume & JD upload (`PDF` / `DOCX`) with ChromaDB retrieval (`resume_collection`, `jd_collection`)
- LangGraph orchestration (`PlannerAgent`, `ResumeAgent`, `JDAgent`, `ATSAgent`, `SkillGapAgent`, `RewriteAgent`, `InterviewAgent`, `SynthesizerAgent`)
- Interactive **3Pigeon Nest** UI, Quick Analysis cards, ATS Bullet Chart, and source citations

### 2. Team 1 — AI-Powered Resume Screening & Job Matching Platform
1. **Batch PDF Resume Upload** (`/recruiter/candidates/upload`)
2. **Structured Extraction** (`CandidateExtractor` — skills, qualifications, experience + years, certifications)
3. **Job Description Builder** (form creation + PDF JD extraction via `/recruiter/jobs` & `/recruiter/jobs/upload`)
4. **Hybrid Matching Algorithm** (`MatchingService` — 45% Skills + 30% Semantic `all-MiniLM-L6-v2` + 12% Experience + 8% Qualifications + 5% Certifications)
5. **Suitability Scores & Rankings** (`#1..#N`, component breakdown, recommendations)
6. **Shortlisted & Rejected Dashboard** (KPI cards, tabs, manual status override, optional AI review)
7. **Skill-Based Candidate Search** (`ALL` / `ANY` skill filters, keyword search, min experience/score/status)
8. **Persistent Application & Matching History** (`SQLite` + CSV export)

### 3. Java Spring Boot & Enterprise DevOps CI/CD Stack
- **Java 8 & Spring Boot 2.7.18** service (`pom.xml`, `src/main/java/com/pigeonai/recruitment/`) with Apache PDFBox parsing & Python RAG bridge (`PythonAIBridgeService`)
- **JUnit 5 & JaCoCo** test suites (`src/test/java/com/pigeonai/recruitment/`)
- **SonarQube & SonarScanner** quality configuration (`sonar-project.properties`)
- **JFrog Artifactory** publishing configuration (`devops/artifactory/settings.xml`)
- **Jenkins Declarative Pipeline** (`Jenkinsfile`) & Docker DevOps stack (`devops/docker-compose.devops.yml`)

---

## Quick Start

### Python FastAPI & Streamlit UI
```powershell
python -m venv .pigeon
.\.pigeon\Scripts\pip install -r requirements.txt
copy .env.example .env

# Terminal 1: FastAPI backend (port 8000)
.\.pigeon\Scripts\uvicorn.exe backend.main:app --host 127.0.0.1 --port 8000

# Terminal 2: Streamlit Obsidian & Amber UI (port 8501)
.\.pigeon\Scripts\streamlit.exe run frontend/app.py --server.address 127.0.0.1 --server.port 8501
```

### Java Spring Boot, Maven & JUnit
```bash
mvn clean test package
```
See `docs/DEVOPS_SETUP.md` for SonarQube, Artifactory, and Jenkins configuration.

---

## Project Report (Anna University Format — 20 Pages)
- PDF (20 pages): `docs/3PigeonAI_Anna_University_Project_Report.pdf`
- Editable Word Document: `docs/3PigeonAI_Anna_University_Project_Report.docx`
- Interactive HTML Viewer: `docs/3PigeonAI_Project_Report_Interactive.html`
