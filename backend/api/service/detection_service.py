from queries.detection_queries import get_captures_with_detections, get_capture_by_id, get_all_species
from sqlalchemy.orm import Session
from datetime import datetime
from fastapi import HTTPException
from schemas import DetectionListResponse, DetectionSummary, DetectionDetails, DetectedObject
from typing import List

def fetch_species_list(db: Session) -> List[str]:
    """Retorna lista de todas as espécies disponíveis"""
    return get_all_species(db)

def fetch_detections(db: Session, skip: int, limit: int, page: int, limit_per_page: int,
                     species: str = None, from_: str = None, to: str = None, search_term: str = None) -> DetectionListResponse:

    from_dt = datetime.fromisoformat(from_) if from_ else None
    to_dt = datetime.fromisoformat(to) if to else None

    captures, total_count = get_captures_with_detections(
        db, skip=skip, limit=limit, species=species, from_dt=from_dt, to_dt=to_dt, search_term=search_term
    )

    items = []
    for capture in captures:
        # Agrupa todas as detecções desta captura
        detected_objects = [
            DetectedObject(
                id=str(det.id),
                species=det.species_label,
                confidence=det.confidence,
                bbox=det.bbox
            )
            for det in capture.detections
        ]
        
        items.append(
            DetectionSummary(
                id=str(capture.id),  # Adiciona id para compatibilidade
                capture_id=str(capture.id),
                timestamp=capture.captured_at.isoformat(),
                image=capture.image.id if capture.image else None,
                camera=capture.camera.code if capture.camera else None,
                location=capture.location,
                detections=detected_objects
            )
        )

    totalPages = (total_count + limit_per_page - 1) // limit_per_page

    return DetectionListResponse(
        items=items,
        total=total_count,
        page=page,
        totalPages=totalPages
    )

def fetch_detection_by_id(db: Session, capture_id: str) -> DetectionDetails:
    
    capture = get_capture_by_id(db, capture_id)
    if not capture:
        raise HTTPException(status_code=404, detail="Capture not found")
    
    # Agrupa todas as detecções desta captura
    detected_objects = [
        DetectedObject(
            id=str(det.id),
            species=det.species_label,
            confidence=det.confidence,
            bbox=det.bbox
        )
        for det in capture.detections
    ]
    
    return DetectionDetails(
        id=str(capture.id),  # Adiciona id para compatibilidade
        capture_id=str(capture.id),
        timestamp=capture.captured_at.isoformat(),
        image=capture.image.id if capture.image else None,
        camera=capture.camera.code if capture.camera else None,
        weather={"temperature": capture.temperature,
                 "condition": capture.weather} if capture.temperature or capture.weather else None,
        location=capture.location,
        detections=detected_objects
    )