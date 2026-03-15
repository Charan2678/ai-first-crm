from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app import models, schemas


def _normalise_list(value: list[str] | str | None) -> list[str]:
    if value is None:
        return []
    if isinstance(value, list):
        return [item.strip() for item in value if item and item.strip()]
    return [item.strip() for item in value.split(",") if item.strip()]


def _serialise_list(value: list[str] | str | None) -> str:
    return " | ".join(_normalise_list(value))


def _deserialise_list(value: str | None) -> list[str]:
    if not value:
        return []
    return [item.strip() for item in value.split("|") if item.strip()]


def get_or_create_hcp(
    db: Session,
    *,
    name: str,
    specialty: str | None = None,
    hospital: str | None = None,
) -> models.HCP:
    statement = select(models.HCP).where(func.lower(models.HCP.name) == name.lower())
    hcp = db.scalar(statement)
    if hcp:
        if specialty and not hcp.specialty:
            hcp.specialty = specialty
        if hospital and not hcp.hospital:
            hcp.hospital = hospital
        db.commit()
        db.refresh(hcp)
        return hcp

    hcp = models.HCP(
        name=name,
        specialty=specialty or "Unknown Specialty",
        hospital=hospital or "Unknown Hospital",
    )
    db.add(hcp)
    db.commit()
    db.refresh(hcp)
    return hcp


def create_interaction(db: Session, payload: schemas.InteractionCreate) -> models.Interaction:
    hcp = get_or_create_hcp(db, name=payload.hcp_name)
    timestamp = datetime.combine(payload.date, payload.time)

    interaction = models.Interaction(
        hcp_id=hcp.id,
        interaction_type=payload.interaction_type,
        topics=_serialise_list(payload.topics_discussed),
        materials_shared=_serialise_list(payload.materials_shared),
        samples_distributed=payload.samples_distributed,
        sentiment=payload.sentiment,
        outcomes=payload.outcomes,
        follow_up=payload.follow_up_actions,
        notes=payload.notes,
        timestamp=timestamp,
    )
    db.add(interaction)
    db.commit()
    db.refresh(interaction)
    return interaction


def list_interactions(db: Session) -> list[models.Interaction]:
    statement = (
        select(models.Interaction)
        .options(joinedload(models.Interaction.hcp))
        .order_by(models.Interaction.timestamp.desc())
    )
    return list(db.scalars(statement).unique().all())


def get_interaction(db: Session, interaction_id: int) -> models.Interaction | None:
    statement = (
        select(models.Interaction)
        .options(joinedload(models.Interaction.hcp))
        .where(models.Interaction.id == interaction_id)
    )
    return db.scalar(statement)


def update_interaction(db: Session, payload: schemas.InteractionUpdate) -> models.Interaction:
    interaction = get_interaction(db, payload.interaction_id)
    if interaction is None:
        raise ValueError(f"Interaction {payload.interaction_id} was not found")

    if payload.hcp_name:
        hcp = get_or_create_hcp(db, name=payload.hcp_name)
        interaction.hcp_id = hcp.id
        interaction.hcp = hcp

    if payload.interaction_type is not None:
        interaction.interaction_type = payload.interaction_type
    if payload.topics_discussed is not None:
        interaction.topics = _serialise_list(payload.topics_discussed)
    if payload.materials_shared is not None:
        interaction.materials_shared = _serialise_list(payload.materials_shared)
    if payload.samples_distributed is not None:
        interaction.samples_distributed = payload.samples_distributed
    if payload.sentiment is not None:
        interaction.sentiment = payload.sentiment
    if payload.outcomes is not None:
        interaction.outcomes = payload.outcomes
    if payload.follow_up_actions is not None:
        interaction.follow_up = payload.follow_up_actions
    if payload.notes is not None:
        interaction.notes = payload.notes
    if payload.date is not None and payload.time is not None:
        interaction.timestamp = datetime.combine(payload.date, payload.time)

    db.add(interaction)
    db.commit()
    db.refresh(interaction)
    return interaction


def get_hcp_by_name(db: Session, hcp_name: str) -> models.HCP | None:
    statement = (
        select(models.HCP)
        .options(joinedload(models.HCP.interactions))
        .where(func.lower(models.HCP.name) == hcp_name.lower())
    )
    return db.scalar(statement)


def serialize_interaction(interaction: models.Interaction) -> schemas.InteractionRead:
    return schemas.InteractionRead(
        id=interaction.id,
        hcp_id=interaction.hcp_id,
        hcp_name=interaction.hcp.name,
        interaction_type=interaction.interaction_type,
        topics_discussed=_deserialise_list(interaction.topics),
        materials_shared=_deserialise_list(interaction.materials_shared),
        samples_distributed=interaction.samples_distributed,
        sentiment=interaction.sentiment,
        outcomes=interaction.outcomes,
        follow_up_actions=interaction.follow_up,
        notes=interaction.notes,
        timestamp=interaction.timestamp,
    )


def seed_database(db: Session) -> None:
    from app.sample_data import SAMPLE_HCPS, SAMPLE_INTERACTIONS

    if db.scalar(select(func.count(models.HCP.id))) > 0:
        return

    for hcp_data in SAMPLE_HCPS:
        get_or_create_hcp(db, **hcp_data)

    for interaction_data in SAMPLE_INTERACTIONS:
        create_interaction(db, schemas.InteractionCreate(**interaction_data))
