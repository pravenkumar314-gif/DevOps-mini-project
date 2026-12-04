package com.pigeonai.recruitment.exception;

/**
 * Thrown when a requested candidate, job description, or application record does not exist.
 */
public class ResourceNotFoundException extends RuntimeException {

    public ResourceNotFoundException(String message) {
        super(message);
    }
}
