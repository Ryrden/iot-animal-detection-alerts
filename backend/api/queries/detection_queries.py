from sqlalchemy.orm import Session
from models import Detection, Capture
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload, aliased
from models import Detection, Capture, Camera, Image

def get_detections_with_count(db: Session, skip=0, limit=50, species=None, from_dt=None, to_dt=None):
    capture_alias = aliased(Capture)

    query = db.query(Detection).join(capture_alias, Detection.capture_id == capture_alias.id)
    
    if species:
        query = query.filter(Detection.species_label == species)
    if from_dt:
        query = query.filter(capture_alias.captured_at >= from_dt)
    if to_dt:
        query = query.filter(capture_alias.captured_at <= to_dt)

    total_count = query.count()
    
    # TODO: Verificar aqui se ta funcionando, nao ta respondendo no Front
    detections = query.options(
        joinedload(Detection.capture).joinedload(Capture.camera),
        joinedload(Detection.capture).joinedload(Capture.image)
    ).order_by(capture_alias.captured_at.desc()).offset(skip).limit(limit).all()

    return detections, total_count

def get_detection_by_id(db: Session, detection_id: str):
    # TODO: Verificar aqui se ta funcionando, nao ta respondendo no Front
    return db.query(Detection).options(
        joinedload(Detection.capture).joinedload(Capture.camera),
        joinedload(Detection.capture).joinedload(Capture.image)
    ).filter(Detection.id == detection_id).first()
