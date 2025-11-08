from sqlalchemy.orm import Session
from models import Detection, Capture, Species
from sqlalchemy import func, or_
from sqlalchemy.orm import Session, joinedload, aliased
from models import Detection, Capture, Camera, Image
from typing import List

def get_all_species(db: Session) -> List[str]:
    """Retorna lista de todas as espécies cadastradas"""
    species = db.query(Species.label).order_by(Species.label).all()
    return [s.label for s in species]

def get_captures_with_detections(db: Session, skip=0, limit=50, species=None, from_dt=None, to_dt=None, search_term=None):
    query = db.query(Capture)
    
    # Se filtrar por espécie, apenas retorna captures que TÊM essa espécie
    if species:
        query = query.join(Detection).filter(Detection.species_label == species)
    
    if from_dt:
        query = query.filter(Capture.captured_at >= from_dt)
    if to_dt:
        query = query.filter(Capture.captured_at <= to_dt)
    
    # Busca por texto (espécie ou localização)
    if search_term:
        # Precisa fazer join com Detection para buscar por espécie
        if not species:  # Se já fez join acima, não precisa fazer de novo
            query = query.join(Detection)
        query = query.filter(
            or_(
                Detection.species_label.ilike(f"%{search_term}%"),
                Capture.location.ilike(f"%{search_term}%")
            )
        )

    # Remove duplicatas se filtrou por species ou search_term (join pode gerar duplicatas)
    query = query.distinct()
    
    total_count = query.count()
    
    captures = query.options(
        joinedload(Capture.camera),
        joinedload(Capture.image),
        joinedload(Capture.detections).joinedload(Detection.species)
    ).order_by(Capture.captured_at.desc()).offset(skip).limit(limit).all()

    return captures, total_count

def get_capture_by_id(db: Session, capture_id: str):
    return db.query(Capture).options(
        joinedload(Capture.camera),
        joinedload(Capture.image),
        joinedload(Capture.detections).joinedload(Detection.species)
    ).filter(Capture.id == capture_id).first()

# Mantém funções antigas para compatibilidade (deprecated)
def get_detections_with_count(db: Session, skip=0, limit=50, species=None, from_dt=None, to_dt=None):
    """DEPRECATED: Use get_captures_with_detections instead"""
    return get_captures_with_detections(db, skip, limit, species, from_dt, to_dt)

def get_detection_by_id(db: Session, detection_id: str):
    """DEPRECATED: Use get_capture_by_id instead"""
    # Tenta encontrar a detection e retorna a capture
    detection = db.query(Detection).options(
        joinedload(Detection.capture).joinedload(Capture.camera),
        joinedload(Detection.capture).joinedload(Capture.image),
        joinedload(Detection.capture).joinedload(Capture.detections).joinedload(Detection.species)
    ).filter(Detection.id == detection_id).first()
    
    return detection.capture if detection else None
