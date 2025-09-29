from queries.detection_queries import get_detections_with_count
from sqlalchemy.orm import Session
from datetime import datetime
from fastapi import HTTPException
from schemas import DetectionListResponse, DetectionSummary, DetectionDetails

def fetch_detections(db: Session, skip: int, limit: int, page: int, limit_per_page: int,
                     species: str = None, from_: str = None, to: str = None) -> DetectionListResponse:

    from_dt = datetime.fromisoformat(from_) if from_ else None
    to_dt = datetime.fromisoformat(to) if to else None

    detections_query, total_count = get_detections_with_count(
        db, skip=skip, limit=limit, species=species, from_dt=from_dt, to_dt=to_dt
    )

    items = []
    for det in detections_query:
        items.append(
            DetectionSummary(
                id=str(det.id),
                species=det.species_label,
                timestamp=det.capture.captured_at.isoformat(),
                image=det.image.image_url_processed if det.image else None,
                camera=det.capture.camera.code if det.capture.camera else None,
                location=det.capture.location,
                confidence=det.confidence,
            )
        )

    totalPages = (total_count + limit_per_page - 1) // limit_per_page

    return DetectionListResponse(
        items=items,
        total=total_count,
        page=page,
        totalPages=totalPages
    )

def fetch_detection_by_id(db: Session, detection_id: str) -> DetectionDetails:
    from queries.detection_queries import get_detection_by_id
    
    det = get_detection_by_id(db, detection_id)
    if not det:
        raise HTTPException(status_code=404, detail="Detection not found")
    
    return DetectionDetails(
        id=str(det.id),
        species=det.species_label,
        timestamp=det.capture.captured_at.isoformat(),
        image=det.image.image_url_processed if det.image else None,
        camera=det.capture.camera.code if det.capture.camera else None,
        weather={"temperature": getattr(det.capture, "temperature", None),
                 "condition": getattr(det.capture, "weather", None)},
        location=det.capture.location,
        confidence=det.confidence,
    )