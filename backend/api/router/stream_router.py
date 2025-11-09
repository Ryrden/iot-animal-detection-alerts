from fastapi import APIRouter, Depends, HTTPException
from datetime import datetime, timedelta
from service.auth_service import get_db, authenticate
from queries.user_queries import get_camera_by_code
from queries.camera_queries import get_all_cameras
from sqlalchemy.orm import Session
import jwt
import os

router = APIRouter(prefix="/cameras", tags=["Stream"])

SECRET_KEY = os.getenv("JWT_SECRET", "CHANGE_ME_IN_PRODUCTION")
ALGORITHM = "HS256"


@router.get("")
def list_cameras(db: Session = Depends(get_db)):
    """
    Lista todas as câmeras cadastradas (público para Stream Gateway)
    """
    cameras = get_all_cameras(db)
    return {
        "cameras": [
            {
                "code": cam.code,
                "stream_url": getattr(cam, 'stream_url', None),
                "id": str(cam.id)
            }
            for cam in cameras
        ]
    }


@router.get("/{camera_code}/stream-token")
def get_stream_token(
    camera_code: str,
    user=Depends(authenticate),
    db: Session = Depends(get_db)
):
    """
    Gera token JWT de curta duração para autenticação de streaming WebRTC
    """
    # Verifica se câmera existe
    camera = get_camera_by_code(db, camera_code)
    if not camera:
        raise HTTPException(status_code=404, detail="Camera not found")
    
    # Cria payload do token
    payload = {
        "cam": camera_code,
        "sub": user.id,
        "exp": datetime.utcnow() + timedelta(minutes=1),  # Expira em 1 minuto
        "iat": datetime.utcnow()
    }
    
    # Gera token
    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    
    return {
        "token": token,
        "camera_code": camera_code,
        "expires_in": 60
    }
