from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.router import auth_router, metrics_router, detection_router

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    # allow_origins=["http://andromeda.lasdpc.icmc.usp.br:5173"],
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["Set-Cookie"],
)

load_dotenv()

app.include_router(auth_router.router)
app.include_router(metrics_router.router)
app.include_router(detection_router.router)


@app.get("/test")
def root():
    return {"status": "FastAPI backend running!"}
