from fastapi import APIRouter, Query, Depends
from db import SessionLocal
from service import detection_service
from service.auth_service import authenticate
from sqlalchemy.orm import Session
from typing import Optional, List

from schemas import DetectionListResponse, DetectionDetails

router = APIRouter(prefix="/detections", tags=["Detections"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/species", response_model=List[str])
async def get_species_list(
    db=Depends(get_db),
    user=Depends(authenticate),
):
    """Retorna lista de todas as espécies disponíveis"""
    return detection_service.fetch_species_list(db)

@router.get("", response_model=DetectionListResponse)
async def detections(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1),
    from_: Optional[str] = Query(None, alias="from"),
    to: Optional[str] = Query(None, alias="to"),
    species: Optional[str] = None,
    searchTerm: Optional[str] = None,
    db=Depends(get_db),
    user=Depends(authenticate),
):
    skip = (page - 1) * limit
    return detection_service.fetch_detections(
        db, skip=skip, limit=limit, page=page, limit_per_page=limit, 
        species=species, from_=from_, to=to, search_term=searchTerm
    )

@router.get("/{capture_id}", response_model=DetectionDetails)
async def get_detection_by_id(
    capture_id: str,
    db=Depends(get_db),
    user=Depends(authenticate),
):
    return detection_service.fetch_detection_by_id(db, capture_id)

