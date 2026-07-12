from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import crud, schemas
from ..database import get_db

router = APIRouter(prefix="/api/hcps", tags=["hcps"])


@router.get("/", response_model=list[schemas.HCPOut])
def list_hcps(db: Session = Depends(get_db)):
    return crud.list_hcps(db)


@router.post("/", response_model=schemas.HCPOut)
def create_hcp(hcp: schemas.HCPCreate, db: Session = Depends(get_db)):
    return crud.create_hcp(db, hcp)


@router.get("/{hcp_id}", response_model=schemas.HCPOut)
def get_hcp(hcp_id: str, db: Session = Depends(get_db)):
    obj = crud.get_hcp(db, hcp_id)
    if not obj:
        raise HTTPException(404, "HCP not found")
    return obj
