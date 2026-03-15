# Task 1: AI-First CRM HCP Module - LogInteractionScreen (Technical)

## Objective
Design and implement an AI-first Healthcare Professional module for a life-sciences CRM where field representatives can log HCP interactions through:

1. Structured form input
2. Conversational AI chat input

The module prioritizes high-quality capture of interaction evidence while reducing data-entry burden in field workflows.

## Core Requirements Mapping

1. Functionality:
- Deliver a LogInteractionScreen with dual-mode interaction logging (form + chat).

2. Frontend:
- React UI with Redux for state management.
- Google Inter font for enterprise readability.

3. Backend:
- Python FastAPI services exposing interaction APIs.

4. AI Agent Framework:
- LangGraph state-machine orchestration.

5. LLM:
- Groq integration using gemma2-9b-it as primary model.
- llama-3.3-70b-versatile as fallback model.

6. Database:
- PostgreSQL as the default relational store (MySQL-compatible design pattern).

## System Architecture

```text
React + Redux (LogInteractionScreen)
  -> FastAPI (REST API Layer)
    -> LangGraph Agent (Intent + Tool Orchestration)
      -> Groq LLM (gemma2-9b-it, fallback llama-3.3-70b-versatile)
    -> SQLAlchemy CRUD Layer
      -> PostgreSQL
```

## LogInteractionScreen Functional Design

### Left Panel: Structured Interaction Form
Fields:

1. HCP Name
2. Interaction Type
3. Date
4. Time
5. Topics Discussed
6. Materials Shared
7. Samples Distributed
8. Sentiment (Positive, Neutral, Negative)
9. Outcomes
10. Follow-up Actions

Behavior:

1. User can manually fill fields and submit directly.
2. AI chat output can auto-populate these fields for review before submit.
3. User can edit AI-generated values before final persistence.

### Right Panel: Conversational AI Assistant
Capabilities:

1. Accept free-text summaries such as:
- "I met Dr Smith today. We discussed Product X efficacy. He seemed interested but asked for a brochure."

2. Convert unstructured narrative into structured CRM-ready data.
3. Confirm what was extracted and logged.
4. Offer context-aware follow-up suggestions for the rep.

## LangGraph Agent Role

The LangGraph agent is the interaction control layer between user intent and CRM actions. It is responsible for:

1. Interpreting user intent from chat.
2. Selecting one CRM tool for execution.
3. Running tool logic with LLM + database context.
4. Returning structured outputs and business-safe assistant responses.
5. Enforcing a predictable workflow:

```text
User Input
-> LLM Interpretation
-> Tool Selection
-> Database Operation
-> Response Generation
```

## LangGraph Tools (Minimum Five)

### 1. LogInteractionTool (Required)
Purpose:
- Create new interaction records from conversational input.

Responsibilities:

1. Extract entities:
- HCP name
- interaction type
- topics discussed
- sentiment
- follow-up actions

2. Use LLM summarization to standardize outcomes and notes.
3. Persist the record to Interactions table.

Output:
- Structured interaction object and confirmation summary.

### 2. EditInteractionTool (Required)
Purpose:
- Modify previously logged interactions.

Responsibilities:

1. Identify target interaction by ID.
2. Update allowed fields such as sentiment, notes, outcomes, follow-up actions.
3. Return updated structured output with confirmation.

### 3. HCPInfoTool
Purpose:
- Retrieve HCP profile and recent interaction context.

Responsibilities:

1. Fetch HCP metadata (name, specialty, hospital).
2. Return recent interactions to guide next engagement.

### 4. SuggestFollowUpTool
Purpose:
- Generate next-best actions for field reps.

Responsibilities:

1. Read latest interaction signals and HCP profile context.
2. Use LLM to propose concrete follow-up actions.
3. Return a short rationale for each recommendation.

### 5. InteractionSummaryTool
Purpose:
- Produce structured conversation summaries without mandatory DB write.

Responsibilities:

1. Convert chat narrative into concise interaction summary.
2. Highlight key discussion topics, sentiment, and follow-up priorities.

## API Design (FastAPI)

1. POST /log-interaction
- Create interaction from structured form payload.

2. GET /interactions
- Retrieve interaction timeline for CRM review.

3. PUT /edit-interaction
- Update selected interaction fields.

4. POST /agent-chat
- Send conversational input through LangGraph and execute selected tool.

## Database Schema

### Table: HCP
1. id
2. name
3. specialty
4. hospital

### Table: Interactions
1. id
2. hcp_id
3. interaction_type
4. topics
5. sentiment
6. outcomes
7. follow_up
8. timestamp

## Frontend State Strategy (Redux)

1. formDraft:
- Stores current form values.

2. chatMessages:
- Stores conversational timeline.

3. interactions:
- Stores fetched and newly created interactions.

4. loading and error:
- Tracks async API states.

5. AI-to-form sync:
- Agent structured output merges into formDraft, enabling review-before-save.

## LLM Strategy and Reliability

1. Primary model:
- gemma2-9b-it via Groq.

2. Fallback model:
- llama-3.3-70b-versatile.

3. Reliability controls:

1. Structured output schemas for extraction tasks.
2. Fallback invocation when primary model fails.
3. Graceful errors when GROQ_API_KEY is missing.

## Folder Structure

```text
.
|-- backend
|   |-- app
|   |   |-- agent
|   |   |   |-- llm.py
|   |   |   |-- prompts.py
|   |   |   |-- tools.py
|   |   |   `-- workflow.py
|   |   |-- api
|   |   |   `-- routes.py
|   |   |-- config.py
|   |   |-- crud.py
|   |   |-- db.py
|   |   |-- main.py
|   |   |-- models.py
|   |   |-- sample_data.py
|   |   `-- schemas.py
|   |-- .env.example
|   `-- requirements.txt
|-- frontend
|   |-- package.json
|   |-- vite.config.js
|   `-- src
|       |-- api/client.js
|       |-- app/store.js
|       |-- components
|       |   |-- InteractionForm.jsx
|       |   |-- ChatAssistant.jsx
|       |   `-- InteractionTable.jsx
|       |-- features/interactions/interactionSlice.js
|       |-- pages/LogInteractionScreen.jsx
|       |-- App.jsx
|       |-- main.jsx
|       `-- index.css
|-- docker-compose.yml
|-- README.md
`-- Task1_AI_First_CRM_HCP_Module_Technical.md
```

## Setup and Run (PostgreSQL Mode)

1. Start PostgreSQL:

```bash
docker compose up -d
```

2. Configure backend:

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

3. Add Groq key in backend .env:

```env
GROQ_API_KEY=your_groq_api_key
```

4. Run backend:

```bash
uvicorn app.main:app --reload
```

5. Run frontend:

```bash
cd frontend
npm install
npm run dev
```

## Example Test Prompts

1. Log interaction:
- "I met Dr Smith today. We discussed Product X efficacy. He seemed positive and asked for a brochure."

2. Edit interaction:
- "Update interaction 2, set sentiment to Neutral, and add follow-up to schedule a call next week."

3. HCP info:
- "Show me details for Dr Amelia Smith."

4. Follow-up suggestions:
- "Suggest next best actions for Dr Sofia Patel after our oncology meeting."

5. Summary only:
- "Summarize this interaction without saving: Dr Lee discussed access barriers and wants reimbursement data."

## Acceptance Statement

This module satisfies the task by implementing an AI-first LogInteractionScreen with React + Redux frontend, FastAPI backend, LangGraph orchestration, Groq LLM integration (gemma2-9b-it with fallback), and SQL-backed interaction persistence for HCP workflows in life sciences.
