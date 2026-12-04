package com.pigeonai.recruitment.controller;

import static org.mockito.Mockito.when;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.multipart;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.patch;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import com.pigeonai.recruitment.service.PythonAIBridgeService;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.util.Collections;
import org.apache.pdfbox.pdmodel.PDDocument;
import org.apache.pdfbox.pdmodel.PDPage;
import org.apache.pdfbox.pdmodel.PDPageContentStream;
import org.apache.pdfbox.pdmodel.font.PDType1Font;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.mock.mockito.MockBean;
import org.springframework.http.MediaType;
import org.springframework.mock.web.MockMultipartFile;
import org.springframework.test.annotation.DirtiesContext;
import org.springframework.test.web.servlet.MockMvc;

@SpringBootTest
@AutoConfigureMockMvc
@DirtiesContext(classMode = DirtiesContext.ClassMode.AFTER_EACH_TEST_METHOD)
class RecruitmentControllerTest {

    @Autowired
    private MockMvc mockMvc;

    @MockBean
    private PythonAIBridgeService pythonBridge;

    @Test
    void healthEndpointReportsSpringAndPythonStatus() throws Exception {
        when(pythonBridge.checkPythonHealth())
                .thenReturn(Collections.<String, Object>singletonMap("status", "healthy"));

        mockMvc.perform(get("/api/v1/health"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.status").value("healthy"))
                .andExpect(jsonPath("$.pythonAiEngine.status").value("healthy"));
    }

    @Test
    void fullRecruiterRestFlowWorksEndToEnd() throws Exception {
        byte[] pdfBytes = createPdfBytes(
                "PRIYAN S",
                "priyan@example.com",
                "SKILLS",
                "Java, Spring Boot, Maven, JUnit, SQL, Docker",
                "EDUCATION",
                "B.Tech Computer Science",
                "EXPERIENCE",
                "Backend Intern (2 years)"
        );

        MockMultipartFile pdfFile = new MockMultipartFile(
                "files", "priyan.pdf", "application/pdf", pdfBytes);

        // Upload PDF candidate resume
        mockMvc.perform(multipart("/api/v1/candidates/upload").file(pdfFile))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.success").value(true))
                .andExpect(jsonPath("$.uploadedCount").value(1))
                .andExpect(jsonPath("$.candidates[0].candidateName").value("Priyan S"));

        // Create Job Description
        String jobPayload = "{"
                + "\"title\": \"Java DevOps Engineer\","
                + "\"description\": \"Build Spring Boot apps with Maven, JUnit, Jenkins, and SonarQube.\","
                + "\"requiredSkills\": [\"Java\", \"Spring Boot\", \"Maven\", \"JUnit\"],"
                + "\"minExperienceYears\": 1.0,"
                + "\"cutoffScore\": 60.0"
                + "}";

        mockMvc.perform(post("/api/v1/jobs")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(jobPayload))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.job.title").value("Java DevOps Engineer"));

        // Run screening & verify dashboard
        mockMvc.perform(post("/api/v1/jobs/1/screen"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.dashboard.shortlistedCount").value(1))
                .andExpect(jsonPath("$.dashboard.allRanked[0].rank").value(1));

        mockMvc.perform(get("/api/v1/dashboard").param("jobId", "1"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.dashboard.totalCandidates").value(1));

        // Skill search
        mockMvc.perform(get("/api/v1/candidates")
                        .param("skills", "Java,Spring Boot")
                        .param("matchMode", "all"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.totalCount").value(1));

        // Manual status update & history
        mockMvc.perform(patch("/api/v1/applications/1/status")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("{\"status\": \"Rejected\"}"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.application.status").value("Rejected"))
                .andExpect(jsonPath("$.application.manualOverride").value(true));

        mockMvc.perform(get("/api/v1/history").param("jobId", "1"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.count").value(1));
    }

    @Test
    void invalidInputsReturnHttp400() throws Exception {
        MockMultipartFile txtFile = new MockMultipartFile(
                "files", "bad.txt", "text/plain", "not a pdf".getBytes());

        mockMvc.perform(multipart("/api/v1/candidates/upload").file(txtFile))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.success").value(false));

        mockMvc.perform(post("/api/v1/jobs")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("{\"title\":\"\",\"description\":\"short\",\"requiredSkills\":[]}"))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.success").value(false));
    }

    private byte[] createPdfBytes(String... lines) throws IOException {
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
