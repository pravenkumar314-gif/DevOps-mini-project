package com.pigeonai.recruitment.controller;

import com.pigeonai.recruitment.dto.CreateJobRequest;
import com.pigeonai.recruitment.dto.StatusUpdateRequest;
import com.pigeonai.recruitment.exception.InvalidResumeException;
import com.pigeonai.recruitment.model.CandidateProfile;
import com.pigeonai.recruitment.model.JobDescription;
import com.pigeonai.recruitment.model.MatchResult;
import com.pigeonai.recruitment.model.ScreeningSummary;
import com.pigeonai.recruitment.service.RecruitmentService;
import java.io.IOException;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import javax.validation.Valid;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PatchMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.multipart.MultipartFile;

/**
 * REST Controller exposing the 8 Recruitment Screening & Job Matching endpoints.
 */
@RestController
@RequestMapping("/api/v1")
public class RecruitmentController {

    private final RecruitmentService recruitmentService;

    public RecruitmentController(RecruitmentService recruitmentService) {
        this.recruitmentService = recruitmentService;
    }

    @PostMapping("/candidates/upload")
    public Map<String, Object> uploadCandidates(@RequestParam("files") MultipartFile[] files) {
        if (files == null || files.length == 0) {
            throw new InvalidResumeException("Please attach at least one PDF resume.");
        }
        List<CandidateProfile> uploaded = new ArrayList<>();
        for (MultipartFile file : files) {
            try {
                uploaded.add(recruitmentService.registerCandidatePdf(file.getBytes(), file.getOriginalFilename()));
            } catch (IOException ex) {
                throw new InvalidResumeException("Failed reading uploaded file: " + file.getOriginalFilename(), ex);
            }
        }
        Map<String, Object> response = new LinkedHashMap<>();
        response.put("success", true);
        response.put("uploadedCount", uploaded.size());
        response.put("candidates", uploaded);
        return response;
    }

    @GetMapping("/candidates")
    public Map<String, Object> searchCandidates(
            @RequestParam(value = "skills", defaultValue = "") String skills,
            @RequestParam(value = "matchMode", defaultValue = "all") String matchMode,
            @RequestParam(value = "q", defaultValue = "") String query,
            @RequestParam(value = "minExperience", defaultValue = "0.0") double minExperience) {
        List<String> skillFilters = skills.trim().isEmpty()
                ? Collections.<String>emptyList()
                : Arrays.asList(skills.split(","));
        List<CandidateProfile> results = recruitmentService.searchCandidates(
                skillFilters, matchMode, query, minExperience);

        Map<String, Object> response = new LinkedHashMap<>();
        response.put("success", true);
        response.put("totalCount", results.size());
        response.put("candidates", results);
        return response;
    }

    @DeleteMapping("/candidates/{id}")
    public Map<String, Object> deleteCandidate(@PathVariable("id") long id) {
        recruitmentService.deleteCandidate(id);
        Map<String, Object> response = new LinkedHashMap<>();
        response.put("success", true);
        response.put("deletedId", id);
        return response;
    }

    @PostMapping("/jobs")
    public Map<String, Object> createJob(@Valid @RequestBody CreateJobRequest request) {
        JobDescription job = recruitmentService.createJob(request);
        Map<String, Object> response = new LinkedHashMap<>();
        response.put("success", true);
        response.put("job", job);
        return response;
    }

    @GetMapping("/jobs")
    public Map<String, Object> listJobs() {
        List<JobDescription> jobs = recruitmentService.listJobs();
        Map<String, Object> response = new LinkedHashMap<>();
        response.put("success", true);
        response.put("jobs", jobs);
        return response;
    }

    @PostMapping("/jobs/{jobId}/screen")
    public Map<String, Object> screenJob(
            @PathVariable("jobId") long jobId,
            @RequestParam(value = "cutoffScore", required = false) Double cutoffScore) {
        ScreeningSummary summary = recruitmentService.screenJob(jobId, cutoffScore);
        Map<String, Object> response = new LinkedHashMap<>();
        response.put("success", true);
        response.put("dashboard", summary);
        return response;
    }

    @GetMapping("/dashboard")
    public Map<String, Object> getDashboard(@RequestParam("jobId") long jobId) {
        ScreeningSummary summary = recruitmentService.getDashboard(jobId);
        Map<String, Object> response = new LinkedHashMap<>();
        response.put("success", true);
        response.put("dashboard", summary);
        return response;
    }

    @PatchMapping("/applications/{applicationId}/status")
    public Map<String, Object> updateStatus(
            @PathVariable("applicationId") long applicationId,
            @Valid @RequestBody StatusUpdateRequest request) {
        MatchResult updated = recruitmentService.updateApplicationStatus(applicationId, request.getStatus());
        Map<String, Object> response = new LinkedHashMap<>();
        response.put("success", true);
        response.put("application", updated);
        return response;
    }

    @GetMapping("/history")
    public Map<String, Object> getHistory(
            @RequestParam(value = "jobId", required = false) Long jobId,
            @RequestParam(value = "status", required = false) String status) {
        List<MatchResult> history = recruitmentService.getApplicationHistory(jobId, status);
        Map<String, Object> response = new LinkedHashMap<>();
        response.put("success", true);
        response.put("count", history.size());
        response.put("history", history);
        return response;
    }
}
