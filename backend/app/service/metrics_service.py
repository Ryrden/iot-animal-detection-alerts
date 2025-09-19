from app.queries.metrics_queries import get_summary, detections_by_species, detections_by_hour

def fetch_summary(db, start, end):
    return get_summary(db, start, end)

def fetch_by_species(db, start, end):
    return detections_by_species(db, start, end)

def fetch_by_hour(db, start, end):
    return detections_by_hour(db, start, end)
