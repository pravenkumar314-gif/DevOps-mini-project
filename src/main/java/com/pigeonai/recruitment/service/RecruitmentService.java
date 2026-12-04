package com.pigeonai.recruitment.service;

import com.pigeonai.recruitment.dto.CreateJobRequest;
import com.pigeonai.recruitment.exception.ResourceNotFoundException;
import com.pigeonai.recruitment.model.CandidateProfile;
import com.pigeonai.recruitment.model.JobDescription;
import com.pigeonai.recruitment.model.MatchResult;
import com.pigeonai.recruitment.model.ScreeningSummary;
import java.time.Instant;
import java.util.ArrayList;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.atomic.AtomicLong;
import org.springframework.stereotype.Service;

/**
 * Coordinates candidate profiles, job descriptions, screening dashboards,
 * skill-based searches, and persistent application matching history.
 */
@Service
public class RecruitmentService {

    private final CandidateExtractionService extractionService;
    private final MatchingEngineService matchingEngineService;

    private final AtomicLong candidateSeq = new AtomicLong(1);
    private final AtomicLong jobSeq = new AtomicLong(1);
    private final AtomicLong applicationSeq = new AtomicLong(1);

    private final Map<Long, CandidateProfile> candidates = new ConcurrentHashMap<>();
    private final Map<Long, JobDescription> jobs = new ConcurrentHashMap<>();
    private final Map<Long, List<MatchResult>> latestByJob = new ConcurrentHashMap<>();
    private final List<MatchResult> applicationHistory = new CopyOnWriteArrayList<>();

    public RecruitmentService(
            CandidateExtractionService extractionService,
            MatchingEngineService matchingEngineService) {
        this.extractionService = extractionService;
        this.matchingEngineService = matchingEngineService;
    }

    public CandidateProfile registerCandidatePdf(byte[] pdfBytes, String filename) {
        String text = extractionService.extractTextFromPdf(pdfBytes, filename);
        return registerCandidateText(text, filename);
    }

    public CandidateProfile registerCandidateText(String rawText, String filename) {
        CandidateProfile profile = extractionService.extractFromText(rawText, filename);
        long id = candidateSeq.getAndIncrement();
        profile.setId(id);
        candidates.put(id, profile);
        return profile;
    }

    public List<CandidateProfile> listCandidates() {
        return new ArrayList<>(candidates.values());
    }

    public void deleteCandidate(long candidateId) {
        if (candidates.remove(candidateId) == null) {
            throw new ResourceNotFoundException("Candidate #" + candidateId + " not found");
        }
    }

    public JobDescription createJob(CreateJobRequest request) {
        long id = jobSeq.getAndIncrement();
        JobDescription job = new JobDescription();
        job.setId(id);
        job.setTitle(request.getTitle().trim());
        job.setDepartment(request.getDepartment() == null ? "" : request.getDepartment().trim());
        job.setLocation(request.getLocation() == null ? "" : request.getLocation().trim());
        job.setDescription(request.getDescription().trim());
        job.setRequiredSkills(normalizeSkillList(request.getRequiredSkills()));
        job.setPreferredSkills(normalizeSkillList(request.getPreferredSkills()));
        job.setRequiredQualifications(request.getRequiredQualifications() == null ? "" : request.getRequiredQualifications().trim());
        job.setMinExperienceYears(request.getMinExperienceYears());
        job.setPreferredCertifications(request.getPreferredCertifications());
        job.setCutoffScore(request.getCutoffScore());
        job.setCreatedAt(Instant.now().toString());
        jobs.put(id, job);
        return job;
    }

    public List<JobDescription> listJobs() {
        return new ArrayList<>(jobs.values());
    }

    public JobDescription getJob(long jobId) {
        JobDescription job = jobs.get(jobId);
        if (job == null) {
            throw new ResourceNotFoundException("Job Description #" + jobId + " not found");
        }
        return job;
    }

    /**
     * Screen all registered candidates against a job description, rank them,
     * classify shortlisted vs rejected, and record history.
     */
    public ScreeningSummary screenJob(long jobId, Double cutoffOverride) {
        JobDescription job = getJob(jobId);
        List<CandidateProfile> pool = new ArrayList<>(candidates.values());
        if (pool.isEmpty()) {
            throw new IllegalArgumentException("No candidate resumes available to screen.");
        }

        List<MatchResult> ranked = matchingEngineService.rankCandidates(pool, job, cutoffOverride);
        for (MatchResult match : ranked) {
            long appId = applicationSeq.getAndIncrement();
            match.setApplicationId(appId);
            applicationHistory.add(0, match);
        }

        latestByJob.put(jobId, new CopyOnWriteArrayList<>(ranked));
        double effectiveCutoff = cutoffOverride != null ? cutoffOverride : job.getCutoffScore();
        return buildSummary(job, ranked, effectiveCutoff);
    }

    public ScreeningSummary getDashboard(long jobId) {
        JobDescription job = getJob(jobId);
        List<MatchResult> ranked = latestByJob.getOrDefault(jobId, Collections.<MatchResult>emptyList());
        return buildSummary(job, ranked, job.getCutoffScore());
    }

    public MatchResult updateApplicationStatus(long applicationId, String newStatus) {
        for (MatchResult match : applicationHistory) {
            if (match.getApplicationId() == applicationId) {
                match.setStatus(newStatus);
                match.setManualOverride(true);
                return match;
            }
        }
        throw new ResourceNotFoundException("Application #" + applicationId + " not found");
    }

    /**
     * Filter candidates by skills (ALL or ANY), free-text query, and minimum experience.
     */
    public List<CandidateProfile> searchCandidates(
            List<String> requiredSkills,
            String matchMode,
            String query,
            double minExperienceYears) {
        boolean matchAny = "any".equalsIgnoreCase(matchMode);
        String qLower = query == null ? "" : query.trim().toLowerCase(Locale.ROOT);
        List<String> normalizedFilters = normalizeSkillList(requiredSkills);

        List<CandidateProfile> matches = new ArrayList<>();
        for (CandidateProfile cand : candidates.values()) {
            if (cand.getExperienceYears() < minExperienceYears) {
                continue;
            }
            if (!normalizedFilters.isEmpty() && !matchesSkillFilter(cand, normalizedFilters, matchAny)) {
                continue;
            }
            if (!qLower.isEmpty() && !matchesQuery(cand, qLower)) {
                continue;
            }
            matches.add(cand);
        }
        return matches;
    }

    public List<MatchResult> getApplicationHistory(Long jobId, String status) {
        List<MatchResult> filtered = new ArrayList<>();
        for (MatchResult entry : applicationHistory) {
            if (jobId != null && entry.getJobId() != jobId) {
                continue;
            }
            if (status != null && !status.trim().isEmpty()
                    && !"All".equalsIgnoreCase(status)
                    && !status.equalsIgnoreCase(entry.getStatus())) {
                continue;
            }
            filtered.add(entry);
        }
        return filtered;
    }

    private boolean matchesSkillFilter(CandidateProfile cand, List<String> filters, boolean matchAny) {
        List<String> candSkills = cand.getSkills();
        int matched = 0;
        for (String req : filters) {
            String reqLower = req.toLowerCase(Locale.ROOT);
            boolean hasSkill = false;
            for (String cs : candSkills) {
                String csLower = CandidateExtractionService.normalizeSkill(cs).toLowerCase(Locale.ROOT);
                if (csLower.equals(reqLower)) {
                    hasSkill = true;
                    break;
                }
            }
            if (hasSkill) {
                matched++;
            }
        }
        return matchAny ? matched > 0 : matched == filters.size();
    }

    private boolean matchesQuery(CandidateProfile cand, String qLower) {
        String haystack = (
                cand.getCandidateName() + " "
                + cand.getFilename() + " "
                + String.join(" ", cand.getSkills()) + " "
                + String.join(" ", cand.getQualifications()) + " "
                + String.join(" ", cand.getCertifications()) + " "
                + cand.getRawText()
        ).toLowerCase(Locale.ROOT);
        return haystack.contains(qLower);
    }

    private List<String> normalizeSkillList(List<String> rawSkills) {
        if (rawSkills == null) {
            return Collections.emptyList();
        }
        Map<String, String> unique = new LinkedHashMap<>();
        for (String s : rawSkills) {
            String norm = CandidateExtractionService.normalizeSkill(s);
            if (!norm.isEmpty()) {
                unique.put(norm.toLowerCase(Locale.ROOT), norm);
            }
        }
        return new ArrayList<>(unique.values());
    }

    private ScreeningSummary buildSummary(JobDescription job, List<MatchResult> ranked, double cutoff) {
        List<MatchResult> shortlisted = new ArrayList<>();
        List<MatchResult> rejected = new ArrayList<>();
        double totalScore = 0.0;
        double topScore = 0.0;

        for (MatchResult m : ranked) {
            if (MatchResult.STATUS_SHORTLISTED.equals(m.getStatus())) {
                shortlisted.add(m);
            } else {
                rejected.add(m);
            }
            totalScore += m.getSuitabilityScore();
            if (m.getSuitabilityScore() > topScore) {
                topScore = m.getSuitabilityScore();
            }
        }

        ScreeningSummary summary = new ScreeningSummary();
        summary.setJobId(job.getId());
        summary.setJobTitle(job.getTitle());
        summary.setCutoffScore(cutoff);
        summary.setTotalCandidates(ranked.size());
        summary.setShortlistedCount(shortlisted.size());
        summary.setRejectedCount(rejected.size());
        summary.setAverageScore(ranked.isEmpty() ? 0.0 : Math.round((totalScore / ranked.size()) * 10.0) / 10.0);
        summary.setTopScore(topScore);
        summary.setShortlisted(shortlisted);
        summary.setRejected(rejected);
        summary.setAllRanked(ranked);
        return summary;
    }
}
