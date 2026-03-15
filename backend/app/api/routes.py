from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import crud, schemas
from app.agent.workflow import build_agent
from app.db import get_db


router = APIRouter()


@router.post("/log-interaction", response_model=schemas.InteractionRead)
def log_interaction(payload: schemas.InteractionCreate, db: Session = Depends(get_db)):
    interaction = crud.create_interaction(db, payload)
    interaction = crud.get_interaction(db, interaction.id)
    return crud.serialize_interaction(interaction)


@router.get("/interactions", response_model=list[schemas.InteractionRead])
def get_interactions(db: Session = Depends(get_db)):
    return [crud.serialize_interaction(item) for item in crud.list_interactions(db)]


@router.put("/edit-interaction", response_model=schemas.InteractionRead)
def edit_interaction(payload: schemas.InteractionUpdate, db: Session = Depends(get_db)):
    try:
        interaction = crud.update_interaction(db, payload)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    interaction = crud.get_interaction(db, interaction.id)
    return crud.serialize_interaction(interaction)


@router.post("/agent-chat", response_model=schemas.AgentChatResponse)
def agent_chat(payload: schemas.AgentChatRequest, db: Session = Depends(get_db)):
    try:
        agent = build_agent(db)
        result = agent.invoke({"input": payload.message})
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    interaction_payload = result.get("tool_result", {}).get("interaction")
    interaction = schemas.InteractionRead(**interaction_payload) if interaction_payload else None
    return schemas.AgentChatResponse(
        reply=result["reply"],
        tool_used=result["decision"]["tool_name"],
        structured_data=result.get("tool_result", {}).get("structured_data"),
        interaction=interaction,
    )
