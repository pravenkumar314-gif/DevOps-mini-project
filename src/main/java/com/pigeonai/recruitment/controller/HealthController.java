package com.pigeonai.recruitment.controller;

import com.pigeonai.recruitment.dto.RagForwardRequest;
import com.pigeonai.recruitment.service.PythonAIBridgeService;
import java.util.LinkedHashMap;
import java.util.Map;
import javax.validation.Valid;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

/**
 * Health and Python Agentic RAG Bridge Controller.
 */
@RestController
@RequestMapping("/api/v1")
public class HealthController {

    private final PythonAIBridgeService pythonBridge;

    public HealthController(PythonAIBridgeService pythonBridge) {
        this.pythonBridge = pythonBridge;
    }

    @GetMapping("/health")
    public Map<String, Object> health() {
        Map<String, Object> response = new LinkedHashMap<>();
        response.put("status", "healthy");
        response.put("service", "3PigeonAI Spring Boot Recruitment Platform");
        response.put("pythonAiEngine", pythonBridge.checkPythonHealth());
        return response;
    }

    @PostMapping("/ai/query")
    public Map<String, Object> forwardRagQuery(@Valid @RequestBody RagForwardRequest request) {
        return pythonBridge.forwardRagQuery(request.getQuestion());
    }
}
