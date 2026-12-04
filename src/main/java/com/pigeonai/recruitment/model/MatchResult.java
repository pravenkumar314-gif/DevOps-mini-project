package com.pigeonai.recruitment.model;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/**
 * Resume-to-job matching evaluation result and application history entry.
 */
public class MatchResult {

    public static final String STATUS_SHORTLISTED = "Shortlisted";
    public static final String STATUS_REJECTED = "Rejected";

    private long applicationId;
    private long jobId;
    private long candidateId;
    private String jobTitle;
    private String candidateName;
    private String candidateFilename;
    private double suitabilityScore;
    private double skillScore;
    private double keywordScore;
    private double experienceScore;
    private double qualificationScore;
    private double certificationScore;
    private int rank;
    private String status;
    private List<String> matchedSkills;
    private List<String> missingSkills;
    private String recommendation;
    private boolean manualOverride;
    private String evaluatedAt;

    public MatchResult() {
        this.matchedSkills = new ArrayList<>();
        this.missingSkills = new ArrayList<>();
    }

    public long getApplicationId() {
        return applicationId;
    }

    public void setApplicationId(long applicationId) {
        this.applicationId = applicationId;
    }

    public long getJobId() {
        return jobId;
    }

    public void setJobId(long jobId) {
        this.jobId = jobId;
    }

    public long getCandidateId() {
        return candidateId;
    }

    public void setCandidateId(long candidateId) {
        this.candidateId = candidateId;
    }

    public String getJobTitle() {
        return jobTitle;
    }

    public void setJobTitle(String jobTitle) {
        this.jobTitle = jobTitle;
    }

    public String getCandidateName() {
        return candidateName;
    }

    public void setCandidateName(String candidateName) {
        this.candidateName = candidateName;
    }

    public String getCandidateFilename() {
        return candidateFilename;
    }

    public void setCandidateFilename(String candidateFilename) {
        this.candidateFilename = candidateFilename;
    }

    public double getSuitabilityScore() {
        return suitabilityScore;
    }

    public void setSuitabilityScore(double suitabilityScore) {
        this.suitabilityScore = suitabilityScore;
    }

    public double getSkillScore() {
        return skillScore;
    }

    public void setSkillScore(double skillScore) {
        this.skillScore = skillScore;
    }

    public double getKeywordScore() {
        return keywordScore;
    }

    public void setKeywordScore(double keywordScore) {
        this.keywordScore = keywordScore;
    }

    public double getExperienceScore() {
        return experienceScore;
    }

    public void setExperienceScore(double experienceScore) {
        this.experienceScore = experienceScore;
    }

    public double getQualificationScore() {
        return qualificationScore;
    }

    public void setQualificationScore(double qualificationScore) {
        this.qualificationScore = qualificationScore;
    }

    public double getCertificationScore() {
        return certificationScore;
    }

    public void setCertificationScore(double certificationScore) {
        this.certificationScore = certificationScore;
    }

    public int getRank() {
        return rank;
    }

    public void setRank(int rank) {
        this.rank = rank;
    }

    public String getStatus() {
        return status;
    }

    public void setStatus(String status) {
        this.status = status;
    }

    public List<String> getMatchedSkills() {
        return Collections.unmodifiableList(matchedSkills);
    }

    public void setMatchedSkills(List<String> matchedSkills) {
        this.matchedSkills = matchedSkills == null ? new ArrayList<String>() : new ArrayList<>(matchedSkills);
    }

    public List<String> getMissingSkills() {
        return Collections.unmodifiableList(missingSkills);
    }

    public void setMissingSkills(List<String> missingSkills) {
        this.missingSkills = missingSkills == null ? new ArrayList<String>() : new ArrayList<>(missingSkills);
    }

    public String getRecommendation() {
        return recommendation;
    }

    public void setRecommendation(String recommendation) {
        this.recommendation = recommendation;
    }

    public boolean isManualOverride() {
        return manualOverride;
    }

    public void setManualOverride(boolean manualOverride) {
        this.manualOverride = manualOverride;
    }

    public String getEvaluatedAt() {
        return evaluatedAt;
    }

    public void setEvaluatedAt(String evaluatedAt) {
        this.evaluatedAt = evaluatedAt;
    }
}
