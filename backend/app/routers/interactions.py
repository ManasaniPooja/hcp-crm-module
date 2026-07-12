from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import crud, schemas
from ..database import get_db
from ..agent.tools import log_interaction, edit_interaction

router = APIRouter(prefix="/api/interactions", tags=["interactions"])


@router.get("/", response_model=list[schemas.InteractionOut])
def list_interactions(hcp_id: str | None = None, db: Session = Depends(get_db)):
    return crud.list_interactions(db, hcp_id=hcp_id)


@router.get("/{interaction_id}", response_model=schemas.InteractionOut)
def get_interaction(interaction_id: str, db: Session = Depends(get_db)):
    obj = crud.get_interaction(db, interaction_id)
    if not obj:
        raise HTTPException(404, "Interaction not found")
    return obj


@router.post("/")
def create_interaction_structured(payload: schemas.InteractionCreate, db: Session = Depends(get_db)):
    """Structured-form submission path. Delegates to the same
    log_interaction tool the chat agent uses, so both entry points produce
    identically-shaped, LLM-summarized records."""
    hcp = crud.get_hcp(db, payload.hcp_id)
    if not hcp:
        raise HTTPException(404, "HCP not found")

    result = log_interaction.invoke(
        {
            "hcp_name": hcp.name,
            "raw_notes": payload.raw_notes or "",
            "interaction_type": payload.interaction_type.value
            if hasattr(payload.interaction_type, "value")
            else payload.interaction_type,
            "rep_name": payload.rep_name or "Field Rep",
        }
    )
    return {"raw_result": result}


@router.patch("/{interaction_id}")
def update_interaction_structured(
    interaction_id: str, payload: schemas.InteractionUpdate, db: Session = Depends(get_db)
):
    """Structured-form edit path. Uses edit_interaction for each changed
    field so re-summarization logic stays centralized in the tool."""
    updates = payload.model_dump(exclude_unset=True)
    if not updates:
        raise HTTPException(400, "No fields to update")

    results = []
    resummarize = "raw_notes" in updates
    for field, value in updates.items():
        val = value.value if hasattr(value, "value") else value
        results.append(
            edit_interaction.invoke(
                {
                    "interaction_id": interaction_id,
                    "field": field,
                    "new_value": str(val),
                    "resummarize": resummarize and field == "raw_notes",
                }
            )
        )

    obj = crud.get_interaction(db, interaction_id)
    if not obj:
        raise HTTPException(404, "Interaction not found")
    return obj
