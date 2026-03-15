import re
from datetime import datetime
from types import SimpleNamespace
from typing import Type

from langchain_core.messages import BaseMessage
from langchain_groq import ChatGroq
from pydantic import BaseModel

from app.config import settings


def _build_model(model_name: str, temperature: float = 0.1) -> ChatGroq:
    if not settings.groq_api_key:
        raise RuntimeError("GROQ_API_KEY is not configured. Copy backend/.env.example to backend/.env and set the key.")
    return ChatGroq(
        groq_api_key=settings.groq_api_key,
        model_name=model_name,
        temperature=temperature,
    )


def _latest_human_text(messages: list[tuple[str, str]] | list[BaseMessage]) -> str:
    if not messages:
        return ""
    latest = messages[-1]
    if isinstance(latest, tuple):
        return latest[1]
    return getattr(latest, "content", "") or ""


def _extract_name(text: str) -> str:
    patterns = [
        r"dr\.?\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?",
        r"name\s+([A-Za-z]+(?:\s+[A-Za-z]+)?)",
        r"hcp\s+name\s+([A-Za-z]+(?:\s+[A-Za-z]+)?)",
    ]
    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            if match.groups():
                return match.group(1).strip().title()
            return match.group(0).strip().replace("dr ", "Dr. ").replace("Dr ", "Dr. ")
    return "Unknown HCP"


def _extract_topics(text: str) -> list[str]:
    discussed_match = re.search(r"discuss(?:ed|ing)?\s+(.+?)(?:\.|,|$)", text, flags=re.IGNORECASE)
    if discussed_match:
        raw = discussed_match.group(1)
        return [item.strip().rstrip('.') for item in re.split(r",| and ", raw) if item.strip()]
    return [text.strip()[:80]] if text.strip() else []


def _extract_materials(text: str) -> list[str]:
    known = ["brochure", "brochures", "deck", "slides", "paper", "guide", "poster"]
    found = [item.title() for item in known if item in text.lower()]
    return list(dict.fromkeys(found))


def _extract_sentiment(text: str) -> str:
    lowered = text.lower()
    if any(word in lowered for word in ["positive", "interested", "engaged", "good response"]):
        return "Positive"
    if any(word in lowered for word in ["negative", "not interested", "declined", "concerned"]):
        return "Negative"
    return "Neutral"


def _local_structured_response(schema: Type[BaseModel], text: str):
    schema_name = schema.__name__

    if schema_name == "AgentDecision":
        lowered = text.lower()
        if any(word in lowered for word in ["edit", "update", "change"]):
            payload = {
                "tool_name": "EditInteractionTool",
                "rationale": "User asked to modify an interaction.",
                "arguments": {},
            }
            interaction_match = re.search(r"interaction\s+(\d+)", lowered)
            if interaction_match:
                payload["arguments"]["interaction_id"] = int(interaction_match.group(1))
            sentiment_match = re.search(r"positive|neutral|negative", lowered)
            if sentiment_match:
                payload["arguments"]["sentiment"] = sentiment_match.group(0).title()
            return schema(**payload)
        if any(word in lowered for word in ["profile", "details", "what do we know", "info"]):
            return schema(
                tool_name="HCPInfoTool",
                rationale="User requested HCP information.",
                arguments={"hcp_name": _extract_name(text)},
            )
        if any(word in lowered for word in ["follow-up", "follow up", "next action", "next best"]):
            return schema(
                tool_name="SuggestFollowUpTool",
                rationale="User requested follow-up guidance.",
                arguments={"hcp_name": _extract_name(text), "context": text},
            )
        if "summarize" in lowered and "without" in lowered:
            return schema(
                tool_name="InteractionSummaryTool",
                rationale="User requested a summary without saving.",
                arguments={"raw_input": text},
            )
        return schema(
            tool_name="LogInteractionTool",
            rationale="Defaulting to interaction logging for conversational CRM entry.",
            arguments={"raw_input": text},
        )

    if schema_name == "ExtractedInteraction":
        return schema(
            hcp_name=_extract_name(text),
            interaction_type="Meeting",
            date=datetime.now().date().isoformat(),
            time=datetime.now().strftime("%H:%M"),
            topics_discussed=_extract_topics(text),
            materials_shared=_extract_materials(text),
            samples_distributed=0,
            sentiment=_extract_sentiment(text),
            outcomes="Interaction captured from conversational input.",
            follow_up_actions="Review the draft and confirm next action.",
            notes=text.strip(),
        )

    if schema_name == "FollowUpRecommendation":
        return schema(
            recommendations=[
                "Send the most relevant approved product material within 24 hours.",
                "Schedule the next touchpoint for unresolved clinical or access questions.",
                "Document objections and align the next call to those open points.",
            ],
            rationale="Recommendations were generated using local fallback logic because Groq is not configured.",
        )

    if schema_name == "InteractionSummary":
        return schema(
            hcp_name=_extract_name(text),
            summary=f"Interaction summary for {_extract_name(text)}: {text.strip()}",
            key_points=_extract_topics(text),
            sentiment=_extract_sentiment(text),
            follow_up_actions=["Validate extracted details and confirm follow-up plan."],
        )

    raise RuntimeError(f"Unsupported local fallback schema: {schema_name}")


def _local_text_response(messages: list[tuple[str, str]] | list[BaseMessage]):
    text = _latest_human_text(messages)
    summary_match = re.search(r"summary':\s*'([^']+)'", text)
    if summary_match:
        return SimpleNamespace(content=summary_match.group(1))
    if "Tool result:" in text:
        return SimpleNamespace(content="The request was processed successfully using local fallback logic.")
    return SimpleNamespace(content="The agent processed the request using local fallback logic because Groq is not configured.")


def invoke_with_fallback(
    messages: list[tuple[str, str]] | list[BaseMessage],
    *,
    structured_output: Type[BaseModel] | None = None,
    temperature: float = 0.1,
):
    if not settings.groq_api_key:
        if structured_output is not None:
            return _local_structured_response(structured_output, _latest_human_text(messages))
        return _local_text_response(messages)

    last_error: Exception | None = None
    for model_name in [settings.groq_model_primary, settings.groq_model_fallback]:
        try:
            model = _build_model(model_name, temperature=temperature)
            runnable = model.with_structured_output(structured_output) if structured_output else model
            return runnable.invoke(messages)
        except Exception as exc:
            last_error = exc
    if last_error is not None:
        raise last_error
    raise RuntimeError("No Groq model could be initialized")
