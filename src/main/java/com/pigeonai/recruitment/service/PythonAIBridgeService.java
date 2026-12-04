package com.pigeonai.recruitment.service;

import java.util.LinkedHashMap;
import java.util.Map;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.ResponseEntity;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestClientException;
import org.springframework.web.client.RestTemplate;

/**
 * Bridge connecting the Spring Boot DevOps service to the existing Python FastAPI
 * Agentic RAG backend without modifying any existing Python features.
 */
@Service
public class PythonAIBridgeService {

    private static final Logger LOGGER = LoggerFactory.getLogger(PythonAIBridgeService.class);

    private final RestTemplate restTemplate;
    private final String pythonApiUrl;

    public PythonAIBridgeService(
            RestTemplate restTemplate,
            @Value("${pigeonai.python.api.url:http://127.0.0.1:8000}") String pythonApiUrl) {
        this.restTemplate = restTemplate;
        this.pythonApiUrl = pythonApiUrl.replaceAll("/+$", "");
    }

    @SuppressWarnings("unchecked")
    public Map<String, Object> checkPythonHealth() {
        try {
            ResponseEntity<Map> response = restTemplate.getForEntity(pythonApiUrl + "/health", Map.class);
            if (response.getStatusCode().is2xxSuccessful() && response.getBody() != null) {
                return response.getBody();
            }
        } catch (RestClientException ex) {
            LOGGER.debug("Python AI engine unreachable at {}: {}", pythonApiUrl, ex.getMessage());
        }
        Map<String, Object> offline = new LinkedHashMap<>();
        offline.put("status", "offline");
        offline.put("url", pythonApiUrl);
        return offline;
    }

    @SuppressWarnings("unchecked")
    public Map<String, Object> forwardRagQuery(String question) {
        Map<String, Object> payload = new LinkedHashMap<>();
        payload.put("question", question);
        try {
            ResponseEntity<Map> response = restTemplate.postForEntity(pythonApiUrl + "/rag/query", payload, Map.class);
            if (response.getBody() != null) {
                return response.getBody();
            }
        } catch (RestClientException ex) {
            LOGGER.warn("Failed forwarding RAG query to Python backend: {}", ex.getMessage());
        }
        Map<String, Object> fallback = new LinkedHashMap<>();
        fallback.put("success", false);
        fallback.put("message", "Python AI RAG backend is currently unreachable at " + pythonApiUrl);
        return fallback;
    }
}
