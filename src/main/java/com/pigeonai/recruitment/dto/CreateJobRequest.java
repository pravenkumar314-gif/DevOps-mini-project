package com.pigeonai.recruitment.dto;

import java.util.ArrayList;
import java.util.List;
import javax.validation.constraints.DecimalMax;
import javax.validation.constraints.DecimalMin;
import javax.validation.constraints.NotBlank;
import javax.validation.constraints.NotEmpty;
import javax.validation.constraints.Size;

/**
 * Request payload for creating a job description with required skills.
 */
public class CreateJobRequest {

    @NotBlank(message = "Job title is required")
    @Size(min = 2, max = 200, message = "Job title must be between 2 and 200 characters")
    private String title;

    private String department = "";
    private String location = "";

    @NotBlank(message = "Job description is required")
    @Size(min = 10, message = "Job description must be at least 10 characters")
    private String description;

    @NotEmpty(message = "At least one required skill must be provided")
    private List<String> requiredSkills = new ArrayList<>();

    private List<String> preferredSkills = new ArrayList<>();
    private String requiredQualifications = "";

    @DecimalMin(value = "0.0", message = "Minimum experience cannot be negative")
    @DecimalMax(value = "50.0", message = "Minimum experience cannot exceed 50 years")
    private double minExperienceYears = 0.0;

    private List<String> preferredCertifications = new ArrayList<>();

    @DecimalMin(value = "0.0", message = "Cutoff score must be >= 0")
    @DecimalMax(value = "100.0", message = "Cutoff score must be <= 100")
    private double cutoffScore = 65.0;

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
        return requiredSkills;
    }

    public void setRequiredSkills(List<String> requiredSkills) {
        this.requiredSkills = requiredSkills;
    }

    public List<String> getPreferredSkills() {
        return preferredSkills;
    }

    public void setPreferredSkills(List<String> preferredSkills) {
        this.preferredSkills = preferredSkills;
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
        return preferredCertifications;
    }

    public void setPreferredCertifications(List<String> preferredCertifications) {
        this.preferredCertifications = preferredCertifications;
    }

    public double getCutoffScore() {
        return cutoffScore;
    }

    public void setCutoffScore(double cutoffScore) {
        this.cutoffScore = cutoffScore;
    }
}
