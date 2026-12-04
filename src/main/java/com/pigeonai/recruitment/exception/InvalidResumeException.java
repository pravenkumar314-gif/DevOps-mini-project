package com.pigeonai.recruitment.exception;

/**
 * Thrown when an uploaded candidate resume fails PDF validation or text extraction.
 */
public class InvalidResumeException extends RuntimeException {

    public InvalidResumeException(String message) {
        super(message);
    }

    public InvalidResumeException(String message, Throwable cause) {
        super(message, cause);
    }
}
