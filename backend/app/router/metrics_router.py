from fastapi import APIRouter, Depends
from app.db import SessionLocal
from app.service import metrics_service

router = APIRouter(prefix="/metrics", tags=["Metrics"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/summary")
def summary(from_: str, to: str, db=Depends(get_db)):
    return metrics_service.fetch_summary(db, from_, to)

@router.get("/by-species")
def by_species(from_: str, to: str, db=Depends(get_db)):
    return metrics_service.fetch_by_species(db, from_, to)

@router.get("/by-hour")
def by_hour(from_: str, to: str, db=Depends(get_db)):
    return metrics_service.fetch_by_hour(db, from_, to)
