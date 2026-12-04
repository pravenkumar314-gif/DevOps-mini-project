package com.pigeonai.recruitment.service;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.pigeonai.recruitment.model.CandidateProfile;
import com.pigeonai.recruitment.model.JobDescription;
import com.pigeonai.recruitment.model.MatchResult;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

class MatchingEngineServiceTest {

    private MatchingEngineService matchingEngine;
    private JobDescription javaAiJob;

    @BeforeEach
    void setUp() {
        matchingEngine = new MatchingEngineService();

        javaAiJob = new JobDescription();
        javaAiJob.setId(1L);
        javaAiJob.setTitle("Backend Java & AI Engineer");
        javaAiJob.setDescription("Develop Spring Boot microservices, SQL persistence, Docker containers, and Python AI pipelines.");
        javaAiJob.setRequiredSkills(Arrays.asList("Java", "Spring Boot", "SQL", "Docker", "Python"));
        javaAiJob.setPreferredSkills(Arrays.asList("Jenkins", "Kubernetes"));
        javaAiJob.setRequiredQualifications("B.Tech Computer Science");
        javaAiJob.setMinExperienceYears(2.0);
        javaAiJob.setPreferredCertifications(Collections.singletonList("AWS Certified"));
        javaAiJob.setCutoffScore(65.0);
    }

    @Test
    void shouldRankStrongCandidateHigherAndShortlist() {
        CandidateProfile strong = new CandidateProfile();
        strong.setId(10L);
        strong.setCandidateName("Aarav Kumar");
        strong.setFilename("aarav.pdf");
        strong.setSkills(Arrays.asList("Java", "Spring Boot", "SQL", "Docker", "Python", "Jenkins"));
        strong.setQualifications(Collections.singletonList("B.Tech Computer Science and Engineering"));
        strong.setExperience(Collections.singletonList("Backend Engineer - 3 years building Spring Boot microservices and SQL APIs"));
        strong.setExperienceYears(3.0);
        strong.setCertifications(Collections.singletonList("AWS Certified Developer"));
        strong.setRawText("Aarav Kumar Java Spring Boot SQL Docker Python Jenkins microservices pipelines");

        CandidateProfile weak = new CandidateProfile();
        weak.setId(11L);
        weak.setCandidateName("Rohan Das");
        weak.setFilename("rohan.pdf");
        weak.setSkills(Arrays.asList("HTML", "CSS"));
        weak.setQualifications(Collections.singletonList("Diploma"));
        weak.setExperience(Collections.<String>emptyList());
        weak.setExperienceYears(0.0);
        weak.setCertifications(Collections.<String>emptyList());
        weak.setRawText("Rohan Das HTML CSS static websites");

        List<MatchResult> ranked = matchingEngine.rankCandidates(Arrays.asList(weak, strong), javaAiJob, null);

        assertEquals(2, ranked.size());
        assertEquals(1, ranked.get(0).getRank());
        assertEquals("Aarav Kumar", ranked.get(0).getCandidateName());
        assertEquals(MatchResult.STATUS_SHORTLISTED, ranked.get(0).getStatus());
        assertTrue(ranked.get(0).getSuitabilityScore() >= 80.0);
        assertTrue(ranked.get(0).getMissingSkills().isEmpty());

        assertEquals(2, ranked.get(1).getRank());
        assertEquals("Rohan Das", ranked.get(1).getCandidateName());
        assertEquals(MatchResult.STATUS_REJECTED, ranked.get(1).getStatus());
        assertTrue(ranked.get(1).getSuitabilityScore() < 65.0);
        assertTrue(ranked.get(1).getMissingSkills().contains("Java"));
    }
}
