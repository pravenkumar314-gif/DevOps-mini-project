package com.pigeonai.recruitment.model;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/**
 * Structured candidate profile extracted from an uploaded PDF resume.
 */
public class CandidateProfile {

    private long id;
    private String filename;
    private String candidateName;
    private String email;
    private String phone;
    private List<String> skills;
    private List<String> qualifications;
    private List<String> experience;
    private double experienceYears;
    private List<String> certifications;
    private String rawText;
    private String uploadedAt;

    public CandidateProfile() {
        this.skills = new ArrayList<>();
        this.qualifications = new ArrayList<>();
        this.experience = new ArrayList<>();
        this.certifications = new ArrayList<>();
    }

    public long getId() {
        return id;
    }

    public void setId(long id) {
        this.id = id;
    }

    public String getFilename() {
        return filename;
    }

    public void setFilename(String filename) {
        this.filename = filename;
    }

    public String getCandidateName() {
        return candidateName;
    }

    public void setCandidateName(String candidateName) {
        this.candidateName = candidateName;
    }

    public String getEmail() {
        return email;
    }

    public void setEmail(String email) {
        this.email = email;
    }

    public String getPhone() {
        return phone;
    }

    public void setPhone(String phone) {
        this.phone = phone;
    }

    public List<String> getSkills() {
        return Collections.unmodifiableList(skills);
    }

    public void setSkills(List<String> skills) {
        this.skills = skills == null ? new ArrayList<String>() : new ArrayList<>(skills);
    }

    public List<String> getQualifications() {
        return Collections.unmodifiableList(qualifications);
    }

    public void setQualifications(List<String> qualifications) {
        this.qualifications = qualifications == null ? new ArrayList<String>() : new ArrayList<>(qualifications);
    }

    public List<String> getExperience() {
        return Collections.unmodifiableList(experience);
    }

    public void setExperience(List<String> experience) {
        this.experience = experience == null ? new ArrayList<String>() : new ArrayList<>(experience);
    }

    public double getExperienceYears() {
        return experienceYears;
    }

    public void setExperienceYears(double experienceYears) {
        this.experienceYears = experienceYears;
    }

    public List<String> getCertifications() {
        return Collections.unmodifiableList(certifications);
    }

    public void setCertifications(List<String> certifications) {
        this.certifications = certifications == null ? new ArrayList<String>() : new ArrayList<>(certifications);
    }

    public String getRawText() {
        return rawText;
    }

    public void setRawText(String rawText) {
        this.rawText = rawText;
    }

    public String getUploadedAt() {
        return uploadedAt;
    }

    public void setUploadedAt(String uploadedAt) {
        this.uploadedAt = uploadedAt;
    }
}
