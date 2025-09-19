from app.queries.detection_queries import get_detections

def fetch_detections(db, skip, limit):
    return get_detections(db, skip, limit)
