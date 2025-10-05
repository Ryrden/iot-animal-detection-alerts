from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from router import auth_router, metrics_router, detection_router, image_router
from prometheus_fastapi_instrumentator import Instrumentator

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["Set-Cookie"],
)

load_dotenv()

# Include routers
app.include_router(auth_router.router)
app.include_router(metrics_router.router)
app.include_router(detection_router.router)
app.include_router(image_router.router)

# Initialize MQTT consumer when FastAPI starts
import logging
logger = logging.getLogger("mqtt_service")
logger.setLevel(logging.INFO)

Instrumentator().instrument(app).expose(app)

@app.get("/test")
def root():
    return {"status": "FastAPI backend running!"}
