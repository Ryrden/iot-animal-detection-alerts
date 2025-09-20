from fastapi import APIRouter, Depends, Query
from typing import Optional
from db import SessionLocal
from service import metrics_service
from service.auth_service import authenticate

router = APIRouter(prefix="/metrics", tags=["Metrics"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/summary")
def summary(from_: Optional[str] = Query(None, alias="from"),  to: Optional[str] = None, db=Depends(get_db), user=Depends(authenticate)):
    return metrics_service.fetch_summary(db, from_, to)

@router.get("/by-species")
def by_species(from_: Optional[str] = Query(None, alias="from"),  to: Optional[str] = None, db=Depends(get_db), user=Depends(authenticate)):
    return metrics_service.fetch_by_species(db, from_, to)

@router.get("/by-hour")
def by_hour(from_: Optional[str] = Query(None, alias="from"),  to: Optional[str] = None, db=Depends(get_db), user=Depends(authenticate)):
    return metrics_service.fetch_by_hour(db, from_, to)
