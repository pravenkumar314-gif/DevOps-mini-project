package com.pigeonai.recruitment.model;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/**
 * Aggregated recruiter dashboard view for shortlisted and rejected candidates.
 */
public class ScreeningSummary {

    private long jobId;
    private String jobTitle;
    private double cutoffScore;
    private int totalCandidates;
    private int shortlistedCount;
    private int rejectedCount;
    private double averageScore;
    private double topScore;
    private List<MatchResult> shortlisted = new ArrayList<>();
    private List<MatchResult> rejected = new ArrayList<>();
    private List<MatchResult> allRanked = new ArrayList<>();

    public long getJobId() {
        return jobId;
    }

    public void setJobId(long jobId) {
        this.jobId = jobId;
    }

    public String getJobTitle() {
        return jobTitle;
    }

    public void setJobTitle(String jobTitle) {
        this.jobTitle = jobTitle;
    }

    public double getCutoffScore() {
        return cutoffScore;
    }

    public void setCutoffScore(double cutoffScore) {
        this.cutoffScore = cutoffScore;
    }

    public int getTotalCandidates() {
        return totalCandidates;
    }

    public void setTotalCandidates(int totalCandidates) {
        this.totalCandidates = totalCandidates;
    }

    public int getShortlistedCount() {
        return shortlistedCount;
    }

    public void setShortlistedCount(int shortlistedCount) {
        this.shortlistedCount = shortlistedCount;
    }

    public int getRejectedCount() {
        return rejectedCount;
    }

    public void setRejectedCount(int rejectedCount) {
        this.rejectedCount = rejectedCount;
    }

    public double getAverageScore() {
        return averageScore;
    }

    public void setAverageScore(double averageScore) {
        this.averageScore = averageScore;
    }

    public double getTopScore() {
        return topScore;
    }

    public void setTopScore(double topScore) {
        this.topScore = topScore;
    }

    public List<MatchResult> getShortlisted() {
        return Collections.unmodifiableList(shortlisted);
    }

    public void setShortlisted(List<MatchResult> shortlisted) {
        this.shortlisted = shortlisted == null ? new ArrayList<MatchResult>() : new ArrayList<>(shortlisted);
    }

    public List<MatchResult> getRejected() {
        return Collections.unmodifiableList(rejected);
    }

    public void setRejected(List<MatchResult> rejected) {
        this.rejected = rejected == null ? new ArrayList<MatchResult>() : new ArrayList<>(rejected);
    }

    public List<MatchResult> getAllRanked() {
        return Collections.unmodifiableList(allRanked);
    }

    public void setAllRanked(List<MatchResult> allRanked) {
        this.allRanked = allRanked == null ? new ArrayList<MatchResult>() : new ArrayList<>(allRanked);
    }
}
