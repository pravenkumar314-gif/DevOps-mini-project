package com.pigeonai.recruitment.dto;

import javax.validation.constraints.NotBlank;
import javax.validation.constraints.Pattern;

/**
 * Request payload for manually updating candidate application status.
 */
public class StatusUpdateRequest {

    @NotBlank(message = "Status is required")
    @Pattern(regexp = "^(Shortlisted|Rejected)$", message = "Status must be Shortlisted or Rejected")
    private String status;

    public String getStatus() {
        return status;
    }

    public void setStatus(String status) {
        this.status = status;
    }
}
