# Day 07 – Phase 2 (Part 2)

## Completed

- Learned LangGraph shared state concept
- Understood why every agent shares a common state
- Created AgentState using TypedDict
- Designed initial fields for the planner workflow

## Current Architecture

User
↓
Planner Agent
↓
Resume Agent
↓
Answer

## Part 5 Completed

### LangGraph Workflow

- Installed LangGraph
- Created StateGraph
- Added Planner node
- Added Resume node
- Connected START → Planner
- Connected Planner → Resume
- Connected Resume → END
- Compiled the graph successfully

Current Workflow

START
↓
Planner Agent
↓
Resume Agent
↓
END

## Part 6 Completed

### FastAPI Integration

- Connected LangGraph with FastAPI
- API now invokes the graph instead of RAGService directly
- Added sources to AgentState
- Completed the first end-to-end Agentic RAG workflow

### Current Workflow

User
↓
FastAPI
↓
LangGraph
↓
Planner Agent
↓
Resume Agent
↓
RAG Service
↓
LLM
↓
Response