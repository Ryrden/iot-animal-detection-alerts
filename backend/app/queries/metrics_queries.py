from sqlalchemy.orm import Session
from sqlalchemy import func
from sqlalchemy import func, distinct, cast, DATE
from models import Detection, Capture
from datetime import datetime, timedelta

def get_metrics_summary(db: Session):
    total_detections = db.query(func.count(Detection.id)).scalar()

    unique_species = db.query(func.count(distinct(Detection.species_label))).scalar()

    today_total = (
        db.query(func.count(Detection.id))
        .join(Capture, Detection.capture_id == Capture.id)
        .filter(cast(Capture.captured_at, DATE) == func.current_date())
        .scalar()
    )

    average_confidence = db.query(func.avg(Detection.confidence)).scalar() or 0.0

    return {
        "totalDetections": total_detections,
        "uniqueIdentifiedSpecies": unique_species,
        "todayTotalDetections": today_total,
        "averageConfidence": float(average_confidence),
    }


def detections_by_species(db: Session, start, end):
    rows = (
        db.query(Detection.species_label, func.count(Detection.id))
        .join(Capture)
        .filter(Capture.captured_at.between(start, end))
        .group_by(Detection.species_label)
        .all()
    )
    return [{"species": r[0], "count": r[1]} for r in rows]

def get_hourly_metrics(db: Session):
    now = datetime.utcnow()
    since = now - timedelta(hours=24)

    results = (
        db.query(
            func.date_part('hour', Capture.captured_at).label('hour'),
            func.count(Detection.id).label('detections')
        )
        .join(Capture, Detection.capture_id == Capture.id)
        .filter(Capture.captured_at >= since)
        .group_by(func.date_part('hour', Capture.captured_at))
        .order_by(func.date_part('hour', Capture.captured_at))
        .all()
    )

    return [
        {"hour": f"{int(r.hour):02d}-{(int(r.hour)+1)%24:02d}", "detections": r.detections}
        for r in results
    ]