from sqlalchemy.orm import Session
from app.models import Detection, Capture
from sqlalchemy import func

def get_detections(db: Session, skip=0, limit=50):
    return (
        db.query(Detection)
        .join(Capture)
        .order_by(Capture.captured_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )
