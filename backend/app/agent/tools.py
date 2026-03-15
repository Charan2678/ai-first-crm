from datetime import datetime
from typing import Literal

from langchain_core.tools import tool
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app import crud, schemas
from app.agent.llm import invoke_with_fallback
from app.agent.prompts import FOLLOW_UP_PROMPT, LOG_EXTRACTION_PROMPT, SUMMARY_PROMPT


class ExtractedInteraction(BaseModel):
    hcp_name: str
    interaction_type: str = "In-Person Visit"
    date: str | None = None
    time: str | None = None
    topics_discussed: list[str] = Field(default_factory=list)
    materials_shared: list[str] = Field(default_factory=list)
    samples_distributed: int = 0
    sentiment: Literal["Positive", "Neutral", "Negative"] = "Neutral"
    outcomes: str = ""
    follow_up_actions: str = ""
    notes: str = ""


class FollowUpRecommendation(BaseModel):
    recommendations: list[str]
    rationale: str


class InteractionSummary(BaseModel):
    hcp_name: str
    summary: str
    key_points: list[str]
    sentiment: Literal["Positive", "Neutral", "Negative"] = "Neutral"
    follow_up_actions: list[str] = Field(default_factory=list)


def _parse_iso_date(value: str | None) -> datetime:
    now = datetime.now()
    if not value:
        return now
    for pattern in ["%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M", "%Y-%m-%d"]:
        try:
            return datetime.strptime(value, pattern)
        except ValueError:
            continue
    return now


def build_tools(db: Session) -> dict[str, object]:
    @tool("LogInteractionTool")
    def log_interaction_tool(raw_input: str) -> dict:
        """Extract CRM fields from natural language and persist a new interaction."""

        extracted = invoke_with_fallback(
            [
                ("system", LOG_EXTRACTION_PROMPT),
                ("human", raw_input),
            ],
            structured_output=ExtractedInteraction,
        )
        parsed_timestamp = _parse_iso_date(
            f"{extracted.date or datetime.now().date().isoformat()} {extracted.time or datetime.now().strftime('%H:%M')}"
        )
        interaction = crud.create_interaction(
            db,
            schemas.InteractionCreate(
                hcp_name=extracted.hcp_name,
                interaction_type=extracted.interaction_type,
                date=parsed_timestamp.date(),
                time=parsed_timestamp.time().replace(second=0, microsecond=0),
                topics_discussed=extracted.topics_discussed,
                materials_shared=extracted.materials_shared,
                samples_distributed=extracted.samples_distributed,
                sentiment=extracted.sentiment,
                outcomes=extracted.outcomes or None,
                follow_up_actions=extracted.follow_up_actions or None,
                notes=extracted.notes or None,
            ),
        )
        record = crud.serialize_interaction(interaction)
        return {
            "status": "logged",
            "interaction": record.model_dump(mode="json"),
            "structured_data": {
                "hcp_name": record.hcp_name,
                "interaction_type": record.interaction_type,
                "date": record.timestamp.date().isoformat(),
                "time": record.timestamp.strftime("%H:%M"),
                "topics_discussed": record.topics_discussed,
                "materials_shared": record.materials_shared,
                "samples_distributed": record.samples_distributed,
                "sentiment": record.sentiment,
                "outcomes": record.outcomes,
                "follow_up_actions": record.follow_up_actions,
                "notes": record.notes,
            },
            "summary": f"Logged interaction for {record.hcp_name} with sentiment {record.sentiment}.",
        }

    @tool("EditInteractionTool")
    def edit_interaction_tool(
        interaction_id: int | None = None,
        sentiment: str | None = None,
        notes: str | None = None,
        follow_up_actions: str | None = None,
        outcomes: str | None = None,
    ) -> dict:
        """Update an existing interaction entry."""

        if interaction_id is None:
            return {
                "status": "needs_interaction_id",
                "summary": "An interaction ID is required to edit a previously logged interaction.",
                "structured_data": {
                    "sentiment": sentiment,
                    "notes": notes,
                    "follow_up_actions": follow_up_actions,
                    "outcomes": outcomes,
                },
            }

        update_payload = schemas.InteractionUpdate(
            interaction_id=interaction_id,
            sentiment=sentiment,
            notes=notes,
            follow_up_actions=follow_up_actions,
            outcomes=outcomes,
        )
        interaction = crud.update_interaction(db, update_payload)
        record = crud.serialize_interaction(interaction)
        return {
            "status": "updated",
            "interaction": record.model_dump(mode="json"),
            "structured_data": record.model_dump(mode="json"),
            "summary": f"Updated interaction {record.id} for {record.hcp_name}.",
        }

    @tool("HCPInfoTool")
    def hcp_info_tool(hcp_name: str) -> dict:
        """Fetch HCP profile details and the most recent interactions."""

        hcp = crud.get_hcp_by_name(db, hcp_name)
        if hcp is None:
            return {
                "status": "not_found",
                "summary": f"No HCP named {hcp_name} was found in the CRM.",
            }
        recent = sorted(hcp.interactions, key=lambda item: item.timestamp, reverse=True)[:3]
        return {
            "status": "found",
            "hcp": {
                "id": hcp.id,
                "name": hcp.name,
                "specialty": hcp.specialty,
                "hospital": hcp.hospital,
            },
            "recent_interactions": [crud.serialize_interaction(item).model_dump(mode="json") for item in recent],
            "summary": f"Found {hcp.name}, {hcp.specialty} at {hcp.hospital}.",
        }

    @tool("SuggestFollowUpTool")
    def suggest_follow_up_tool(hcp_name: str, context: str = "") -> dict:
        """Recommend next-best actions for the field rep."""

        hcp = crud.get_hcp_by_name(db, hcp_name)
        profile = {
            "name": hcp.name if hcp else hcp_name,
            "specialty": hcp.specialty if hcp else "Unknown Specialty",
            "hospital": hcp.hospital if hcp else "Unknown Hospital",
            "recent_interactions": [
                crud.serialize_interaction(item).model_dump(mode="json")
                for item in sorted(hcp.interactions, key=lambda item: item.timestamp, reverse=True)[:3]
            ]
            if hcp
            else [],
        }
        recommendation = invoke_with_fallback(
            [
                ("system", FOLLOW_UP_PROMPT),
                ("human", f"Profile: {profile}\nAdditional context: {context}"),
            ],
            structured_output=FollowUpRecommendation,
        )
        return {
            "status": "recommended",
            "hcp": profile,
            "recommendations": recommendation.recommendations,
            "rationale": recommendation.rationale,
            "summary": f"Generated {len(recommendation.recommendations)} follow-up actions for {profile['name']}",
        }

    @tool("InteractionSummaryTool")
    def interaction_summary_tool(raw_input: str) -> dict:
        """Generate a structured interaction summary without saving to the database."""

        summary = invoke_with_fallback(
            [
                ("system", SUMMARY_PROMPT),
                ("human", raw_input),
            ],
            structured_output=InteractionSummary,
        )
        return {
            "status": "summarized",
            "structured_data": summary.model_dump(mode="json"),
            "summary": summary.summary,
        }

    return {
        "LogInteractionTool": log_interaction_tool,
        "EditInteractionTool": edit_interaction_tool,
        "HCPInfoTool": hcp_info_tool,
        "SuggestFollowUpTool": suggest_follow_up_tool,
        "InteractionSummaryTool": interaction_summary_tool,
    }
