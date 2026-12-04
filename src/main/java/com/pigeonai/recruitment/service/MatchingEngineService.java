package com.pigeonai.recruitment.service;

import com.pigeonai.recruitment.model.CandidateProfile;
import com.pigeonai.recruitment.model.JobDescription;
import com.pigeonai.recruitment.model.MatchResult;
import java.time.Instant;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Comparator;
import java.util.HashSet;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import org.springframework.stereotype.Service;

/**
 * Deterministic Resume-to-Job Matching & Ranking Engine.
 * Combines Required/Preferred Skills (45%), Contextual Keyword Alignment (25%),
 * Experience Fit (15%), Qualifications (10%), and Certifications (5%).
 */
@Service
public class MatchingEngineService {

    private static final double WEIGHT_SKILLS = 0.45;
    private static final double WEIGHT_KEYWORDS = 0.25;
    private static final double WEIGHT_EXPERIENCE = 0.15;
    private static final double WEIGHT_QUALIFICATIONS = 0.10;
    private static final double WEIGHT_CERTIFICATIONS = 0.05;

    private static final Pattern WORD_PATTERN = Pattern.compile("[a-z]{3,}");
    private static final Set<String> STOP_WORDS = new HashSet<>(Arrays.asList(
            "and", "the", "for", "with", "that", "this", "from", "are", "you", "will",
            "have", "has", "our", "your", "job", "role", "required", "experience", "skills"
    ));

    /**
     * Evaluate a single candidate against a job description.
     */
    public MatchResult evaluateCandidate(CandidateProfile candidate, JobDescription job, Double cutoffOverride) {
        double cutoff = cutoffOverride != null ? cutoffOverride : job.getCutoffScore();
        String rawText = candidate.getRawText() == null ? "" : candidate.getRawText();
        String rawLower = rawText.toLowerCase(Locale.ROOT);

        Set<String> candSkillsLower = new LinkedHashSet<>();
        for (String s : candidate.getSkills()) {
            candSkillsLower.add(CandidateExtractionService.normalizeSkill(s).toLowerCase(Locale.ROOT));
        }

        List<String> matchedSkills = new ArrayList<>();
        List<String> missingSkills = new ArrayList<>();

        double skillScore = computeSkillScore(job, candSkillsLower, rawText, matchedSkills, missingSkills);
        double keywordScore = computeKeywordScore(job, rawLower);
        double experienceScore = computeExperienceScore(candidate, job);
        double qualificationScore = computeQualificationScore(candidate, job, rawLower);
        double certificationScore = computeCertificationScore(candidate, job, rawLower);

        double suitability = roundOneDecimal(
                WEIGHT_SKILLS * skillScore
                + WEIGHT_KEYWORDS * keywordScore
                + WEIGHT_EXPERIENCE * experienceScore
                + WEIGHT_QUALIFICATIONS * qualificationScore
                + WEIGHT_CERTIFICATIONS * certificationScore
        );
        suitability = Math.max(0.0, Math.min(100.0, suitability));

        String status = suitability >= cutoff ? MatchResult.STATUS_SHORTLISTED : MatchResult.STATUS_REJECTED;
        String recommendation = buildRecommendation(job, candidate, status, suitability, cutoff, matchedSkills, missingSkills);

        MatchResult result = new MatchResult();
        result.setJobId(job.getId());
        result.setCandidateId(candidate.getId());
        result.setJobTitle(job.getTitle());
        result.setCandidateName(candidate.getCandidateName());
        result.setCandidateFilename(candidate.getFilename());
        result.setSuitabilityScore(suitability);
        result.setSkillScore(skillScore);
        result.setKeywordScore(keywordScore);
        result.setExperienceScore(experienceScore);
        result.setQualificationScore(qualificationScore);
        result.setCertificationScore(certificationScore);
        result.setStatus(status);
        result.setMatchedSkills(matchedSkills);
        result.setMissingSkills(missingSkills);
        result.setRecommendation(recommendation);
        result.setEvaluatedAt(Instant.now().toString());
        return result;
    }

    /**
     * Evaluate and rank a list of candidates descending by suitability score.
     */
    public List<MatchResult> rankCandidates(
            List<CandidateProfile> candidates,
            JobDescription job,
            Double cutoffOverride) {
        List<MatchResult> results = new ArrayList<>();
        for (CandidateProfile candidate : candidates) {
            results.add(evaluateCandidate(candidate, job, cutoffOverride));
        }

        results.sort(
                Comparator.comparingDouble(MatchResult::getSuitabilityScore)
                        .thenComparingDouble(MatchResult::getSkillScore)
                        .thenComparingDouble(MatchResult::getKeywordScore)
                        .reversed()
        );

        for (int i = 0; i < results.size(); i++) {
            results.get(i).setRank(i + 1);
        }
        return results;
    }

    private double computeSkillScore(
            JobDescription job,
            Set<String> candSkillsLower,
            String rawText,
            List<String> matchedSkills,
            List<String> missingSkills) {
        List<String> reqSkills = job.getRequiredSkills();
        double baseScore;
        if (reqSkills.isEmpty()) {
            baseScore = Math.min(100.0, candSkillsLower.size() * 10.0);
        } else {
            int matchedCount = 0;
            for (String req : reqSkills) {
                String norm = CandidateExtractionService.normalizeSkill(req);
                String normLower = norm.toLowerCase(Locale.ROOT);
                if (candSkillsLower.contains(normLower) || CandidateExtractionService.containsTerm(rawText, norm)) {
                    matchedSkills.add(norm);
                    matchedCount++;
                } else {
                    missingSkills.add(norm);
                }
            }
            baseScore = (matchedCount * 100.0) / reqSkills.size();
        }

        double prefBonus = 0.0;
        List<String> prefSkills = job.getPreferredSkills();
        if (!prefSkills.isEmpty()) {
            int bonusMatches = 0;
            for (String pref : prefSkills) {
                String norm = CandidateExtractionService.normalizeSkill(pref);
                if (candSkillsLower.contains(norm.toLowerCase(Locale.ROOT))
                        || CandidateExtractionService.containsTerm(rawText, norm)) {
                    bonusMatches++;
                }
            }
            prefBonus = (bonusMatches * 10.0) / prefSkills.size();
        }
        return roundOneDecimal(Math.min(100.0, baseScore + prefBonus));
    }

    private double computeKeywordScore(JobDescription job, String rawLower) {
        String jdText = (job.getTitle() + " " + job.getDescription()).toLowerCase(Locale.ROOT);
        Set<String> tokens = new LinkedHashSet<>();
        Matcher matcher = WORD_PATTERN.matcher(jdText);
        while (matcher.find()) {
            String tok = matcher.group();
            if (!STOP_WORDS.contains(tok)) {
                tokens.add(tok);
            }
        }
        if (tokens.isEmpty()) {
            return 50.0;
        }
        int hits = 0;
        for (String tok : tokens) {
            if (rawLower.contains(tok)) {
                hits++;
            }
        }
        return roundOneDecimal(Math.min(100.0, (hits * 100.0) / tokens.size()));
    }

    private double computeExperienceScore(CandidateProfile candidate, JobDescription job) {
        double minExp = job.getMinExperienceYears();
        double candExp = candidate.getExperienceYears();
        if (minExp <= 0.0) {
            return roundOneDecimal(Math.min(100.0, 75.0 + Math.min(candidate.getExperience().size(), 5) * 5.0));
        }
        if (candExp >= minExp) {
            return 100.0;
        }
        if (candExp > 0.0) {
            return roundOneDecimal(Math.min(90.0, (candExp / minExp) * 85.0));
        }
        return candidate.getExperience().isEmpty() ? 15.0 : 35.0;
    }

    private double computeQualificationScore(CandidateProfile candidate, JobDescription job, String rawLower) {
        String reqQual = job.getRequiredQualifications();
        List<String> candQuals = candidate.getQualifications();
        if (reqQual == null || reqQual.trim().isEmpty()) {
            return candQuals.isEmpty() ? 60.0 : 95.0;
        }
        String candQualLower = String.join(" ", candQuals).toLowerCase(Locale.ROOT);
        int reqLevel = degreeLevel(reqQual.toLowerCase(Locale.ROOT));
        int candLevel = degreeLevel(candQualLower);
        double levelScore = (reqLevel == 0 || candLevel >= reqLevel) ? 100.0 : Math.max(40.0, (candLevel * 85.0) / reqLevel);

        Set<String> reqTokens = new LinkedHashSet<>();
        Matcher m = WORD_PATTERN.matcher(reqQual.toLowerCase(Locale.ROOT));
        while (m.find()) {
            String tok = m.group();
            if (!STOP_WORDS.contains(tok) && !tok.equals("degree")) {
                reqTokens.add(tok);
            }
        }
        if (reqTokens.isEmpty()) {
            return roundOneDecimal(levelScore);
        }
        int overlap = 0;
        for (String t : reqTokens) {
            if (candQualLower.contains(t) || rawLower.contains(t)) {
                overlap++;
            }
        }
        double domainScore = (overlap * 100.0) / reqTokens.size();
        return roundOneDecimal(0.6 * levelScore + 0.4 * domainScore);
    }

    private double computeCertificationScore(CandidateProfile candidate, JobDescription job, String rawLower) {
        List<String> prefCerts = job.getPreferredCertifications();
        List<String> candCerts = candidate.getCertifications();
        if (!prefCerts.isEmpty()) {
            String candCertsLower = String.join(" ", candCerts).toLowerCase(Locale.ROOT);
            int hits = 0;
            for (String cert : prefCerts) {
                String low = cert.toLowerCase(Locale.ROOT);
                if (candCertsLower.contains(low) || rawLower.contains(low)) {
                    hits++;
                }
            }
            return roundOneDecimal((hits * 100.0) / prefCerts.size());
        }
        if (candCerts.size() >= 2) {
            return 100.0;
        }
        return candCerts.size() == 1 ? 80.0 : 55.0;
    }

    private int degreeLevel(String textLower) {
        if (textLower.contains("phd") || textLower.contains("ph.d") || textLower.contains("doctorate")) {
            return 4;
        }
        if (textLower.contains("m.tech") || textLower.contains("m.sc") || textLower.contains("mca") || textLower.contains("master")) {
            return 3;
        }
        if (textLower.contains("b.tech") || textLower.contains("b.e") || textLower.contains("b.sc") || textLower.contains("bachelor")) {
            return 2;
        }
        if (textLower.contains("diploma") || textLower.contains("associate")) {
            return 1;
        }
        return 0;
    }

    private String buildRecommendation(
            JobDescription job,
            CandidateProfile candidate,
            String status,
            double score,
            double cutoff,
            List<String> matched,
            List<String> missing) {
        StringBuilder sb = new StringBuilder();
        if (MatchResult.STATUS_SHORTLISTED.equals(status)) {
            sb.append(candidate.getCandidateName())
              .append(" is shortlisted for ")
              .append(job.getTitle())
              .append(" (")
              .append(score)
              .append("/100, cutoff ")
              .append(cutoff)
              .append("). ");
        } else {
            sb.append(candidate.getCandidateName())
              .append(" is not shortlisted for ")
              .append(job.getTitle())
              .append(" (")
              .append(score)
              .append("/100, below cutoff ")
              .append(cutoff)
              .append("). ");
        }
        if (!matched.isEmpty()) {
            sb.append("Matched skills: ").append(String.join(", ", matched)).append(". ");
        }
        if (!missing.isEmpty()) {
            sb.append("Missing required skills: ").append(String.join(", ", missing)).append(".");
        }
        return sb.toString().trim();
    }

    private double roundOneDecimal(double val) {
        return Math.round(val * 10.0) / 10.0;
    }
}
