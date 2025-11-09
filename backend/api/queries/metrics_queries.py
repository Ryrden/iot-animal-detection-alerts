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


def detections_by_species(db: Session):
    rows = (
        db.query(Detection.species_label, func.count(Detection.id))
        .join(Capture)
        .group_by(Detection.species_label)
        .all()
    )
    return [{"specie": r[0], "count": r[1]} for r in rows]

def get_hourly_metrics(db: Session):
    """Retorna detecções das últimas 24 horas, agrupadas por hora (horário Brasil)"""
    now = datetime.utcnow()
    since = now - timedelta(hours=24)

    # Query para contar detecções por hora (UTC)
    results = (
        db.query(
            func.date_part('hour', Capture.captured_at).label('hour'),
            func.count(Detection.id).label('detections')
        )
        .join(Capture, Detection.capture_id == Capture.id)
        .filter(Capture.captured_at >= since)
        .group_by(func.date_part('hour', Capture.captured_at))
        .all()
    )

    # Converte UTC para Brasil (UTC-3) e agrupa
    hour_data_brazil = {}
    for r in results:
        brazil_hour = (int(r.hour) - 3) % 24  # UTC-3
        hour_data_brazil[brazil_hour] = hour_data_brazil.get(brazil_hour, 0) + r.detections

    # Hora atual no Brasil
    current_hour_brazil = (now.hour - 3) % 24

    # Monta array de 24 horas terminando na hora atual
    hourly_metrics = []
    for i in range(24):
        hour = (current_hour_brazil - 23 + i) % 24
        hourly_metrics.append({
            "hour": f"{hour:02d}h",
            "detections": hour_data_brazil.get(hour, 0)
        })

    return hourly_metrics