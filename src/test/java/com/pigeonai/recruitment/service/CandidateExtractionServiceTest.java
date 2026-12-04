package com.pigeonai.recruitment.service;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.pigeonai.recruitment.exception.InvalidResumeException;
import com.pigeonai.recruitment.model.CandidateProfile;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import org.apache.pdfbox.pdmodel.PDDocument;
import org.apache.pdfbox.pdmodel.PDPage;
import org.apache.pdfbox.pdmodel.PDPageContentStream;
import org.apache.pdfbox.pdmodel.font.PDType1Font;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

class CandidateExtractionServiceTest {

    private CandidateExtractionService extractionService;

    @BeforeEach
    void setUp() {
        extractionService = new CandidateExtractionService();
    }

    @Test
    void shouldExtractTextFromValidPdfAndParseStructuredProfile() throws IOException {
        byte[] pdfBytes = createSamplePdf(
                "PRIYAN S",
                "priyan@example.com | +91-9876543210",
                "SKILLS",
                "Python, Java, Spring Boot, PostgreSQL, Docker, PyTorch",
                "EDUCATION",
                "B.Tech Artificial Intelligence and Data Science - CGPA 8.7",
                "EXPERIENCE",
                "Software Intern - Acme AI Labs (18 months)",
                "CERTIFICATIONS",
                "AWS Certified Cloud Practitioner"
        );

        String text = extractionService.extractTextFromPdf(pdfBytes, "priyan_resume.pdf");
        CandidateProfile profile = extractionService.extractFromText(text, "priyan_resume.pdf");

        assertEquals("Priyan S", profile.getCandidateName());
        assertEquals("priyan@example.com", profile.getEmail());
        assertTrue(profile.getSkills().contains("Python"));
        assertTrue(profile.getSkills().contains("Java"));
        assertTrue(profile.getSkills().contains("Spring Boot"));
        assertTrue(profile.getSkills().contains("PostgreSQL"));
        assertFalse(profile.getQualifications().isEmpty());
        assertFalse(profile.getExperience().isEmpty());
        assertEquals(1.5, profile.getExperienceYears());
        assertTrue(profile.getCertifications().get(0).contains("AWS Certified"));
    }

    @Test
    void shouldRejectNonPdfResumeUploads() {
        byte[] dummy = "Resume text".getBytes();
        assertThrows(InvalidResumeException.class,
                () -> extractionService.extractTextFromPdf(dummy, "resume.txt"));
        assertThrows(InvalidResumeException.class,
                () -> extractionService.extractTextFromPdf(new byte[0], "resume.pdf"));
    }

    @Test
    void shouldNormalizeSkillAliasesConsistently() {
        assertEquals("Python", CandidateExtractionService.normalizeSkill("py"));
        assertEquals("PostgreSQL", CandidateExtractionService.normalizeSkill("postgres"));
        assertEquals("Spring Boot", CandidateExtractionService.normalizeSkill("springboot"));
        assertEquals("Kubernetes", CandidateExtractionService.normalizeSkill("k8s"));
    }

    private byte[] createSamplePdf(String... lines) throws IOException {
        try (PDDocument doc = new PDDocument();
             ByteArrayOutputStream out = new ByteArrayOutputStream()) {
            PDPage page = new PDPage();
            doc.addPage(page);
            try (PDPageContentStream stream = new PDPageContentStream(doc, page)) {
                stream.setFont(PDType1Font.HELVETICA, 11);
                stream.beginText();
                stream.newLineAtOffset(50, 740);
                for (String line : lines) {
                    stream.showText(line);
                    stream.newLineAtOffset(0, -16);
                }
                stream.endText();
            }
            doc.save(out);
            return out.toByteArray();
        }
    }
}
