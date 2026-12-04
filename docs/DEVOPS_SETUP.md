# 3PigeonAI DevOps & Spring Boot Guide

This guide documents the **Java / Spring Boot / Maven / JUnit / Git / SonarQube / SonarScanner / Artifactory / Jenkins** setup that runs alongside the existing Python FastAPI (`8000`) and Streamlit (`8501`) application without changing any existing features or UI.

## Architecture Overview

- **Existing Python AI & UI Stack (Unchanged)**
  - FastAPI AI & Recruiter Engine: `http://127.0.0.1:8000`
  - Streamlit Obsidian & Amber UI: `http://127.0.0.1:8501`
- **Spring Boot Recruitment Service (`pom.xml`, Java 8)**
  - Runs on port `8080` (`src/main/java/com/pigeonai/recruitment/RecruitmentPlatformApplication.java`)
  - Bridges to the Python RAG engine via `pigeonai.python.api.url=http://127.0.0.1:8000` (`/api/v1/health`, `/api/v1/ai/query`)
  - Exposes Recruitment Screening & Job Matching REST APIs under `/api/v1/*` with Apache PDFBox PDF parsing and JUnit 5 test coverage.

## 1. Local Build & JUnit Tests (Maven)

```bash
mvn clean test package
```

Outputs:
- Compiled bytecode: `target/classes` and `target/test-classes`
- JUnit XML reports: `target/surefire-reports/*.xml`
- JaCoCo XML coverage report: `target/site/jacoco/jacoco.xml`
- Packaged executable JAR artifact: `target/pigeonai-recruitment-platform-1.0.0-SNAPSHOT.jar`

## 2. SonarQube & SonarScanner Quality Checks

Configuration files:
- `sonar-project.properties` (root)
- `pom.xml` (`sonar-maven-plugin` + `jacoco-maven-plugin`)

Run analysis locally using Maven or standalone `sonar-scanner`:

```bash
# Option A: Maven SonarScanner plugin
mvn clean verify sonar:sonar -Dsonar.host.url=http://localhost:9000 -Dsonar.token=<YOUR_SONAR_TOKEN>

# Option B: Standalone SonarScanner CLI (after mvn test)
sonar-scanner -Dsonar.host.url=http://localhost:9000 -Dsonar.token=<YOUR_SONAR_TOKEN>
```

Recommended SonarQube Quality Gate conditions:
- Coverage on New Code >= 80%
- Duplicated Lines (%) <= 3%
- Reliability Rating = A (0 Bugs)
- Security Rating = A (0 Vulnerabilities)
- Maintainability Rating = A

## 3. JFrog Artifactory Publishing

Maven `distributionManagement` in `pom.xml` targets:
- Releases: `${artifactory.url}/libs-release-local` (`id: artifactory-releases`)
- Snapshots: `${artifactory.url}/libs-snapshot-local` (`id: artifactory-snapshots`)

Authentication is parameterized via environment variables in `devops/artifactory/settings.xml` (`ARTIFACTORY_USER`, `ARTIFACTORY_PASSWORD`).

Manual publish:

```bash
mvn deploy -DskipTests -s devops/artifactory/settings.xml -Dartifactory.url=http://localhost:8081/artifactory
```

## 4. Jenkins CI/CD Pipeline (`Jenkinsfile`)

Required Jenkins plugins & setup:
1. Install plugins: **Pipeline**, **Git**, **Maven Integration**, **JUnit**, **SonarQube Scanner**.
2. Configure **Manage Jenkins -> System -> SonarQube servers** with Name `SonarQube`, server URL, and token credential.
3. Configure **SonarQube Webhook** (`<JENKINS_URL>/sonarqube-webhook/`) so `waitForQualityGate` receives Quality Gate results.
4. Add Jenkins **Username with password** credential with ID `artifactory-credentials`.
5. Create a **Pipeline** job pointing to this Git repository and script path `Jenkinsfile`.

Optional local DevOps servers with Docker:

```bash
docker compose -f devops/docker-compose.devops.yml up -d
```
