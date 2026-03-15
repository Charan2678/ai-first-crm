# AI-First CRM HCP Interaction Logging System

A full-stack CRM interaction logging system for pharmaceutical field representatives. The application supports both structured form entry and conversational AI for logging Healthcare Professional interactions.

## Task 1 requirement checklist

- LogInteractionScreen supports both structured form and conversational chat logging.
- Frontend uses React with Redux state management and Google Inter font.
- Backend uses Python FastAPI.
- LangGraph is used as the AI agent framework.
- Groq model integration uses `gemma2-9b-it` with fallback `llama-3.3-70b-versatile`.
- Database layer is PostgreSQL-compatible (SQLAlchemy + PostgreSQL URL by default).
- LangGraph tools include `LogInteractionTool`, `EditInteractionTool`, `HCPInfoTool`, `SuggestFollowUpTool`, and `InteractionSummaryTool`.

## Submission scope for this repository

This repository is prepared for code submission only:

- Frontend code is included in `frontend/`.
- Backend code is included in `backend/`.
- Setup, architecture, API, and tool details are documented in this `README.md`.
- Video recording content is intentionally not included in this repository.

## GitHub submission checklist (README + code only)

Before submitting your GitHub URL, verify the following:

1. Both frontend and backend are pushed to the same repository.
2. `README.md` includes:
  - project objective,
  - architecture,
  - LangGraph workflow,
  - all 5 mandatory tools,
  - API endpoints,
  - setup and run steps.
3. Sensitive files are excluded (`.env`, secrets, local artifacts).
4. `docker-compose.yml` and dependency files are present for reproducible setup.

## Quick push commands

Use these commands from the project root to publish the current code and README:

```bash
git init
git add .
git commit -m "Task 1: AI-First CRM HCP module"
git branch -M main
git remote add origin <your-github-repo-url>
git push -u origin main
```

## System architecture

```text
React + Redux UI
  -> FastAPI application
    -> LangGraph agent
      -> Groq LLMs (gemma2-9b-it, fallback llama-3.3-70b-versatile)
    -> SQLAlchemy service layer
      -> PostgreSQL
```

### Folder structure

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
|   |-- .env.example
|   |-- package.json
|   |-- vite.config.js
|   `-- src
|       |-- api
|       |   `-- client.js
|       |-- app
|       |   `-- store.js
|       |-- components
|       |   |-- ChatAssistant.jsx
|       |   |-- InteractionForm.jsx
|       |   `-- InteractionTable.jsx
|       |-- features
|       |   `-- interactions
|       |       `-- interactionSlice.js
|       |-- pages
|       |   `-- LogInteractionScreen.jsx
|       |-- App.jsx
|       |-- index.css
|       `-- main.jsx
|-- docker-compose.yml
`-- README.md
```

## LangGraph agent workflow

```mermaid
graph TD
    A[User Input] --> B[LLM interpretation]
    B --> C[Tool selection]
    C --> D[Database or reasoning tool]
    D --> E[Response generation]
```

The agent uses a simple LangGraph state machine with three nodes:

1. `interpret_input`: Groq model classifies the user intent and emits a tool decision.
2. `execute_tool`: The selected tool runs against the database or the LLM.
3. `compose_response`: The assistant returns a CRM-safe natural language response.

## Tooling overview

### 1. LogInteractionTool
- Extracts HCP name, interaction type, topics, sentiment, materials, outcomes, and follow-up actions from free text.
- Uses the Groq-backed LLM to convert the conversation into a structured CRM payload.
- Persists the interaction in PostgreSQL.

### 2. EditInteractionTool
- Updates a previously logged interaction.
- Supports edits to sentiment, notes, outcomes, and follow-up actions.

### 3. HCPInfoTool
- Retrieves HCP profile metadata and recent interactions from the database.

### 4. SuggestFollowUpTool
- Uses the LLM to recommend next-best actions for sales reps based on HCP profile and recent engagement history.

### 5. InteractionSummaryTool
- Generates a structured summary without writing to the database.
- Useful for testing extraction behavior before persisting records.

## Database schema

### HCP
- `id`
- `name`
- `specialty`
- `hospital`

### Interactions
- `id`
- `hcp_id`
- `interaction_type`
- `topics`
- `materials_shared`
- `samples_distributed`
- `sentiment`
- `outcomes`
- `follow_up`
- `notes`
- `timestamp`

## API surface

- `POST /log-interaction`
- `GET /interactions`
- `PUT /edit-interaction`
- `POST /agent-chat`
- `GET /health`

## Setup instructions

### 1. Start PostgreSQL

Use Docker:

```bash
docker compose up -d
```

### 2. Configure backend

Use Python 3.11 or 3.12 for the backend virtual environment. The current LangChain and LangGraph dependency stack is more reliable there than on Python 3.14.

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Update `.env` with your Groq API key.

### 3. Start FastAPI

```bash
cd backend
uvicorn app.main:app --reload
```

### 4. Configure frontend

```bash
cd frontend
npm install
copy .env.example .env
npm run dev
```

The UI runs at `http://localhost:5173` and the API runs at `http://localhost:8000`.

## Demo instructions

1. Start PostgreSQL, the backend, and the frontend.
2. Open the log interaction page in the browser.
3. Use the left panel to submit a structured interaction directly.
4. Use the right panel to type a natural-language meeting summary.
5. Confirm that the AI-generated structure appears in the form and recent interaction list.
6. Test edit and lookup flows through `POST /agent-chat` or a REST client.

## Example prompts for testing

### Log a new interaction
- `I met Dr Amelia Smith today at 11 AM. We reviewed Product X efficacy and patient adherence. She was positive and asked for a clinical brochure next week.`
- `Logged a virtual meeting with Dr Benjamin Lee. We discussed Product Y safety, no samples were provided, and he asked for reimbursement information.`

### Fetch HCP context
- `Show me the profile for Dr Sofia Patel.`
- `What do we know about Dr Amelia Smith?`

### Suggest follow-up
- `Suggest follow-up actions for Dr Benjamin Lee after our payer access discussion.`
- `What should I do next for Dr Sofia Patel after the congress conversation?`

### Summarize without saving
- `Summarize this interaction without logging it: Dr Patel asked about biomarker subgroup data and wants a peer-to-peer session.`

### Edit an interaction
- `Update interaction 1 and change sentiment to Neutral. Add a note that she asked for real-world evidence slides.`

## Example seeded data

The backend seeds three HCPs and three interactions on first startup:

- Dr. Amelia Smith, Cardiology, Riverside Medical Center
- Dr. Benjamin Lee, Endocrinology, Metro General Hospital
- Dr. Sofia Patel, Oncology, Summit Cancer Institute

## Architecture notes

- The frontend is a single React screen called `LogInteractionScreen` with Redux state for form drafting and AI chat.
- The backend uses FastAPI, SQLAlchemy, and LangGraph to separate HTTP handling, persistence, and orchestration.
- Groq model fallback is automatic: `gemma2-9b-it` is attempted first, then `llama-3.3-70b-versatile`.
- Seed data makes the app usable immediately after the first backend startup.

## Suggested local demo flow

1. Ask the agent to log a new interaction in natural language.
2. Observe the structured fields auto-populate in the form.
3. Submit a manual edit through the structured form.
4. Ask for HCP details and follow-up recommendations.
5. Review the latest interaction list to validate persistence.
