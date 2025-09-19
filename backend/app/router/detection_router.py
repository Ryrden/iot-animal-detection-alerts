from fastapi import APIRouter, Depends
from app.db import SessionLocal
from app.service import detection_service

router = APIRouter(prefix="/detections", tags=["Detections"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/")
def detections(skip: int = 0, limit: int = 50, db=Depends(get_db)):
    return detection_service.fetch_detections(db, skip, limit)
