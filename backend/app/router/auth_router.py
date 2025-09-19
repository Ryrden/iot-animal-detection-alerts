from fastapi import APIRouter, Depends
from app.service.auth_service import authenticate

router = APIRouter(prefix="/auth", tags=["Auth"])

@router.post("/login")
def login(user = Depends(authenticate)):
    return {"message": "Authenticated", "username": user.username}
