from sqlalchemy.orm import Session
from sqlalchemy import or_

from . import models, schemas


# ---------- HCP ----------
def create_hcp(db: Session, hcp: schemas.HCPCreate) -> models.HCP:
    obj = models.HCP(**hcp.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def list_hcps(db: Session):
    return db.query(models.HCP).order_by(models.HCP.name).all()


def get_hcp(db: Session, hcp_id: str):
    return db.query(models.HCP).filter(models.HCP.id == hcp_id).first()


def find_hcp_by_name(db: Session, name: str):
    """Fuzzy-ish lookup used by the agent when it only has a name string."""
    return (
        db.query(models.HCP)
        .filter(or_(models.HCP.name.ilike(f"%{name}%")))
        .first()
    )


# ---------- Interaction ----------
def create_interaction(db: Session, data: dict) -> models.Interaction:
    obj = models.Interaction(**data)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def update_interaction(db: Session, interaction_id: str, updates: dict):
    obj = db.query(models.Interaction).filter(models.Interaction.id == interaction_id).first()
    if not obj:
        return None
    for k, v in updates.items():
        if v is not None:
            setattr(obj, k, v)
    db.commit()
    db.refresh(obj)
    return obj


def get_interaction(db: Session, interaction_id: str):
    return db.query(models.Interaction).filter(models.Interaction.id == interaction_id).first()


def list_interactions(db: Session, hcp_id: str | None = None):
    q = db.query(models.Interaction)
    if hcp_id:
        q = q.filter(models.Interaction.hcp_id == hcp_id)
    return q.order_by(models.Interaction.interaction_date.desc()).all()


def list_interactions_for_hcp_name(db: Session, hcp_name: str, limit: int = 5):
    hcp = find_hcp_by_name(db, hcp_name)
    if not hcp:
        return []
    return (
        db.query(models.Interaction)
        .filter(models.Interaction.hcp_id == hcp.id)
        .order_by(models.Interaction.interaction_date.desc())
        .limit(limit)
        .all()
    )
