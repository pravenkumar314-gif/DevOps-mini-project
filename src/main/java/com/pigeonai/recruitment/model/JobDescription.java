package com.pigeonai.recruitment.model;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/**
 * Job description created by a recruiter with required skills and thresholds.
 */
public class JobDescription {

    private long id;
    private String title;
    private String department;
    private String location;
    private String description;
    private List<String> requiredSkills;
    private List<String> preferredSkills;
    private String requiredQualifications;
    private double minExperienceYears;
    private List<String> preferredCertifications;
    private double cutoffScore;
    private String createdAt;

    public JobDescription() {
        this.requiredSkills = new ArrayList<>();
        this.preferredSkills = new ArrayList<>();
        this.preferredCertifications = new ArrayList<>();
        this.cutoffScore = 65.0;
    }

    public long getId() {
        return id;
    }

    public void setId(long id) {
        this.id = id;
    }

    public String getTitle() {
        return title;
    }

    public void setTitle(String title) {
        this.title = title;
    }

    public String getDepartment() {
        return department;
    }

    public void setDepartment(String department) {
        this.department = department;
    }

    public String getLocation() {
        return location;
    }

    public void setLocation(String location) {
        this.location = location;
    }

    public String getDescription() {
        return description;
    }

    public void setDescription(String description) {
        this.description = description;
    }

    public List<String> getRequiredSkills() {
        return Collections.unmodifiableList(requiredSkills);
    }

    public void setRequiredSkills(List<String> requiredSkills) {
        this.requiredSkills = requiredSkills == null ? new ArrayList<String>() : new ArrayList<>(requiredSkills);
    }

    public List<String> getPreferredSkills() {
        return Collections.unmodifiableList(preferredSkills);
    }

    public void setPreferredSkills(List<String> preferredSkills) {
        this.preferredSkills = preferredSkills == null ? new ArrayList<String>() : new ArrayList<>(preferredSkills);
    }

    public String getRequiredQualifications() {
        return requiredQualifications;
    }

    public void setRequiredQualifications(String requiredQualifications) {
        this.requiredQualifications = requiredQualifications;
    }

    public double getMinExperienceYears() {
        return minExperienceYears;
    }

    public void setMinExperienceYears(double minExperienceYears) {
        this.minExperienceYears = minExperienceYears;
    }

    public List<String> getPreferredCertifications() {
        return Collections.unmodifiableList(preferredCertifications);
    }

    public void setPreferredCertifications(List<String> preferredCertifications) {
        this.preferredCertifications = preferredCertifications == null
                ? new ArrayList<String>()
                : new ArrayList<>(preferredCertifications);
    }

    public double getCutoffScore() {
        return cutoffScore;
    }

    public void setCutoffScore(double cutoffScore) {
        this.cutoffScore = cutoffScore;
    }

    public String getCreatedAt() {
        return createdAt;
    }

    public void setCreatedAt(String createdAt) {
        this.createdAt = createdAt;
    }
}
