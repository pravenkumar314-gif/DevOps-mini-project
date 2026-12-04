package com.pigeonai.recruitment.dto;

import javax.validation.constraints.NotBlank;

/**
 * Request payload forwarded to the existing Python Career Co-Pilot RAG workflow.
 */
public class RagForwardRequest {

    @NotBlank(message = "Question is required")
    private String question;

    public String getQuestion() {
        return question;
    }

    public void setQuestion(String question) {
        this.question = question;
    }
}
