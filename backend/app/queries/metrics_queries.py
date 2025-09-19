from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models import Detection, Capture

def get_summary(db: Session, start, end):
    total = db.query(func.count(Detection.id)).join(Capture).filter(
        Capture.captured_at.between(start, end)
    ).scalar()
    return {"total_detections": total}

def detections_by_species(db: Session, start, end):
    rows = (
        db.query(Detection.species_label, func.count(Detection.id))
        .join(Capture)
        .filter(Capture.captured_at.between(start, end))
        .group_by(Detection.species_label)
        .all()
    )
    return [{"species": r[0], "count": r[1]} for r in rows]

def detections_by_hour(db: Session, start, end):
    rows = (
        db.query(func.date_trunc("hour", Capture.captured_at), func.count(Detection.id))
        .join(Capture)
        .filter(Capture.captured_at.between(start, end))
        .group_by(func.date_trunc("hour", Capture.captured_at))
        .all()
    )
    return [{"hour": str(r[0]), "count": r[1]} for r in rows]
