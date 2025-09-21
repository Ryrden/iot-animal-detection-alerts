from queries.metrics_queries import get_metrics_summary, detections_by_species, get_hourly_metrics

def fetch_summary(db):
    return get_metrics_summary(db)

def fetch_by_species(db, start, end):
    return detections_by_species(db, start, end)

def fetch_by_hour(db):
    return get_hourly_metrics(db)
