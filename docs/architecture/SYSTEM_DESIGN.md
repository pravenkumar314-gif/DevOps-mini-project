# 3PigeonAI

# System Design Document

---

## Project Name

3PigeonAI

---

## Purpose

Build an Agentic RAG application that assists job seekers by analyzing resumes, comparing them with job descriptions, retrieving career knowledge, and providing personalized recommendations.

---

# System Architecture

User

↓

Streamlit Frontend

↓

FastAPI Backend

↓

Business Services

↓

Document Processing

↓

Agent Layer

↓

RAG Layer

↓

Vector Database

↓

LLM

↓

Response

---

# Major Components

## Frontend

Responsible for:

- User Interface
- Resume Upload
- Job Description Upload
- Display Reports

---

## Backend

Responsible for:

- API Endpoints
- Request Handling
- Service Coordination

---

## Document Layer

Responsible for:

- PDF Parsing
- DOCX Parsing
- Text Cleaning

---

## RAG Layer

Responsible for:

- Chunking
- Embeddings
- Vector Storage
- Retrieval

---

## Agent Layer

Responsible for:

- Planner Agent
- Resume Agent
- Job Description Agent
- Skill Gap Agent
- ATS Agent
- Career Agent

---

## Knowledge Base

Contains

- Resume Guides
- ATS Rules
- Career Articles
- Interview Questions
- AI Engineer Resources

---

## Development Strategy

Development is divided into four phases.

Phase 1

Basic RAG

Phase 2

Agentic AI

Phase 3

Recruiter Intelligence

Phase 4

Production Deployment

---

## Coding Standards

- PEP8
- Type Hints
- Modular Design
- Single Responsibility Principle
- Human Readable Code

---

## Last Updated

Day 0
