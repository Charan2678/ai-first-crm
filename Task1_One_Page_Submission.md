# Task 1 One-Page Submission

## Title
AI-First CRM HCP Module: LogInteractionScreen

## Objective
Design an AI-first CRM module for pharmaceutical field representatives to log Healthcare Professional interactions using either structured form entry or conversational AI chat, with strong data quality and actionable follow-up support.

## Required Tech Stack
1. Frontend: React with Redux
2. Backend: Python FastAPI
3. AI Agent Framework: LangGraph
4. LLM Provider: Groq
5. Primary LLM: gemma2-9b-it
6. Fallback LLM: llama-3.3-70b-versatile
7. Database: PostgreSQL/MySQL
8. UI Font: Google Inter

## LogInteractionScreen Design
### Left Panel: Structured Form
1. HCP Name
2. Interaction Type
3. Date
4. Time
5. Topics Discussed
6. Materials Shared
7. Samples Distributed
8. Sentiment
9. Outcomes
10. Follow-up Actions

### Right Panel: Conversational Chat
1. Rep enters natural language summary
2. AI extracts structured entities
3. Form auto-populates with extracted values
4. Rep reviews/edits and confirms save

## LangGraph Agent Role
The LangGraph agent orchestrates intent recognition, tool selection, database actions, and response composition.

Workflow:
1. User Input
2. LLM Interpretation
3. Tool Selection
4. Database Operation
5. Response Generation

## Mandatory Agent Tools
1. LogInteractionTool
- Captures conversation details using LLM extraction and summarization
- Extracts HCP name, interaction type, topics discussed, sentiment, follow-up actions
- Persists structured record in CRM database

2. EditInteractionTool
- Modifies existing interaction records
- Supports updates to sentiment, notes, outcomes, and follow-up fields

3. HCPInfoTool
- Fetches HCP profile and recent interactions

4. SuggestFollowUpTool
- Recommends next-best actions for sales reps

5. InteractionSummaryTool
- Produces concise structured summary for CRM review

## FastAPI Endpoints
1. POST /log-interaction
2. GET /interactions
3. PUT /edit-interaction
4. POST /agent-chat

## Database Schema
### HCP
1. id
2. name
3. specialty
4. hospital

### Interactions
1. id
2. hcp_id
3. interaction_type
4. topics
5. sentiment
6. outcomes
7. follow_up
8. timestamp

## Value for Life-Sciences Field Teams
1. Faster call logging
2. Better data completeness and standardization
3. Reduced manual entry burden
4. Improved follow-up quality
5. AI-assisted execution with human approval

## Acceptance Summary
This module satisfies the task by implementing an AI-first LogInteractionScreen using React + Redux, FastAPI backend, LangGraph orchestration, Groq LLMs (gemma2-9b-it with fallback), and SQL-backed HCP interaction logging.
