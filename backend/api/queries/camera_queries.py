from sqlalchemy.orm import Session
from models import Camera

def get_all_cameras(db: Session):
    """Retorna todas as câmeras cadastradas"""
    return db.query(Camera).all()
