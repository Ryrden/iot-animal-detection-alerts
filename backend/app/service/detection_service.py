from queries.detection_queries import get_detections
from sqlalchemy.orm import Session
from datetime import datetime
from queries.detection_queries import get_detections
from schemas import DetectionListResponse, Detection

def fetch_detections(db: Session, skip: int, limit: int, page: int, limit_per_page: int,
                     species: str = None, from_: str = None, to: str = None) -> DetectionListResponse:

    from_dt = datetime.fromisoformat(from_) if from_ else None
    to_dt = datetime.fromisoformat(to) if to else None

    detections_query = get_detections(db, skip=skip, limit=limit, species=species, from_dt=from_dt, to_dt=to_dt)

    items = []
    for det in detections_query:
        items.append(
            Detection(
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
        )

    total = len(items)
    totalPages = (total + limit_per_page - 1) // limit_per_page

    return DetectionListResponse(
        items=items,
        total=total,
        page=page,
        totalPages=totalPages
    )