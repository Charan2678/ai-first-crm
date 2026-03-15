# Task 1 Viva Script (2 Minutes)

Good morning. My solution is an AI-first HCP interaction logging module for a life-sciences CRM.

The main screen is LogInteractionScreen, designed for field representatives who need speed and accuracy. It supports two equal workflows. First, a structured form where users manually enter details like HCP name, interaction type, topics, sentiment, outcomes, and follow-up actions. Second, a conversational AI chat where reps type natural language, and the AI converts it into structured CRM fields.

The frontend is built in React with Redux for centralized state management. This allows chat outputs and form values to stay synchronized so users can review and edit AI-generated values before final save.

The backend uses FastAPI and exposes four core endpoints: log interaction, list interactions, edit interaction, and agent chat.

The AI orchestration layer is built with LangGraph. The LangGraph agent handles five steps: user input, LLM interpretation, tool selection, database operation, and response generation.

I defined five business tools for sales workflows. The first is LogInteractionTool, which extracts entities and summarizes interaction details using Groq models. The second is EditInteractionTool, which modifies existing records such as sentiment, notes, and follow-up fields. The other tools are HCPInfoTool, SuggestFollowUpTool, and InteractionSummaryTool.

For LLMs, I use Groq gemma2-9b-it as the primary model and llama-3.3-70b-versatile as fallback. Data is stored in SQL, with PostgreSQL/MySQL-compatible schema covering HCP and Interactions tables.

Overall, this design reduces rep admin effort, improves CRM data quality, and supports smarter next actions while keeping the rep in final control of what gets logged.
