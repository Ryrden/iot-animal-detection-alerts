from sqlalchemy.orm import Session
from models import Detection, Capture
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload, aliased
from models import Detection, Capture, Camera, Image

def get_detections(db: Session, skip=0, limit=50, species=None, from_dt=None, to_dt=None):
    capture_alias = aliased(Capture)

    query = db.query(Detection).options(
        joinedload(Detection.capture).joinedload(Capture.camera),
        joinedload(Detection.image)
    ).join(capture_alias, Detection.capture_id == capture_alias.id)
    print(f"Especie: {species}")

    if species:
        query = query.filter(Detection.species_label == species)
    if from_dt:
        query = query.filter(capture_alias.captured_at >= from_dt)
    if to_dt:
        query = query.filter(capture_alias.captured_at <= to_dt)

    return query.order_by(capture_alias.captured_at.desc()).offset(skip).limit(limit).all()
