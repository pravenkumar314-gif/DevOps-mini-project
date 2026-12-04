package com.pigeonai.recruitment.service;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.pigeonai.recruitment.dto.CreateJobRequest;
import com.pigeonai.recruitment.exception.ResourceNotFoundException;
import com.pigeonai.recruitment.model.CandidateProfile;
import com.pigeonai.recruitment.model.JobDescription;
import com.pigeonai.recruitment.model.MatchResult;
import com.pigeonai.recruitment.model.ScreeningSummary;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

class RecruitmentServiceTest {

    private RecruitmentService recruitmentService;

    @BeforeEach
    void setUp() {
        recruitmentService = new RecruitmentService(
                new CandidateExtractionService(),
                new MatchingEngineService()
        );
    }

    @Test
    void shouldSupportFullRecruitmentWorkflowFromIntakeToHistory() {
        // 1 & 2. Register and extract two candidate resumes
        CandidateProfile c1 = recruitmentService.registerCandidateText(
                "ANANYA RAO\nananya@test.com\nSKILLS\nJava, Spring Boot, Maven, JUnit, SQL, Docker\n"
                + "EDUCATION\nB.Tech Computer Science\nEXPERIENCE\nJava Developer (3 years)\n"
                + "CERTIFICATIONS\nOracle Certified Java Programmer",
                "ananya_rao.pdf"
        );
        CandidateProfile c2 = recruitmentService.registerCandidateText(
                "KARTHIK V\nkarthik@test.com\nSKILLS\nPython, Pandas, Excel\n"
                + "EDUCATION\nB.Sc Statistics\nEXPERIENCE\nData Analyst Intern (6 months)",
                "karthik_v.pdf"
        );
        assertEquals(2, recruitmentService.listCandidates().size());
        assertTrue(c1.getSkills().contains("Spring Boot"));
        assertTrue(c2.getSkills().contains("Python"));

        // 3. Create Job Description with required skills
        CreateJobRequest jobReq = new CreateJobRequest();
        jobReq.setTitle("Senior Java Spring Boot Engineer");
        jobReq.setDescription("Build Spring Boot REST services with Maven, JUnit, Docker, and SQL.");
        jobReq.setRequiredSkills(Arrays.asList("Java", "Spring Boot", "Maven", "JUnit", "SQL"));
        jobReq.setRequiredQualifications("B.Tech Computer Science");
        jobReq.setMinExperienceYears(2.0);
        jobReq.setCutoffScore(65.0);
        JobDescription job = recruitmentService.createJob(jobReq);

        // 4, 5, 6. Match, rank, and verify Shortlisted & Rejected dashboard
        ScreeningSummary summary = recruitmentService.screenJob(job.getId(), null);
        assertEquals(2, summary.getTotalCandidates());
        assertEquals(1, summary.getShortlistedCount());
        assertEquals(1, summary.getRejectedCount());
        assertEquals("Ananya Rao", summary.getShortlisted().get(0).getCandidateName());
        assertEquals("Karthik V", summary.getRejected().get(0).getCandidateName());

        // Manual override updates dashboard & history
        long rejectedAppId = summary.getRejected().get(0).getApplicationId();
        MatchResult overridden = recruitmentService.updateApplicationStatus(rejectedAppId, MatchResult.STATUS_SHORTLISTED);
        assertTrue(overridden.isManualOverride());
        assertEquals(2, recruitmentService.getDashboard(job.getId()).getShortlistedCount());

        // 7. Skill-based filtering (ALL vs ANY + min experience)
        List<CandidateProfile> javaDevs = recruitmentService.searchCandidates(
                Arrays.asList("Java", "Spring Boot"), "all", "", 2.0);
        assertEquals(1, javaDevs.size());
        assertEquals("Ananya Rao", javaDevs.get(0).getCandidateName());

        List<CandidateProfile> either = recruitmentService.searchCandidates(
                Arrays.asList("Spring Boot", "Pandas"), "any", "", 0.0);
        assertEquals(2, either.size());

        // 8. History filtering
        List<MatchResult> allHistory = recruitmentService.getApplicationHistory(job.getId(), "All");
        assertEquals(2, allHistory.size());
        assertEquals(2, recruitmentService.getApplicationHistory(job.getId(), "Shortlisted").size());

        // Delete & error handling
        recruitmentService.deleteCandidate(c2.getId());
        assertEquals(1, recruitmentService.listCandidates().size());
        assertThrows(ResourceNotFoundException.class, () -> recruitmentService.getJob(999L));
    }

    @Test
    void shouldFailScreeningWhenNoCandidatesExist() {
        CreateJobRequest req = new CreateJobRequest();
        req.setTitle("DevOps Engineer");
        req.setDescription("Manage Jenkins, SonarQube, and Artifactory pipelines.");
        req.setRequiredSkills(Collections.singletonList("Jenkins"));
        JobDescription job = recruitmentService.createJob(req);

        assertThrows(IllegalArgumentException.class, () -> recruitmentService.screenJob(job.getId(), null));
    }
}
