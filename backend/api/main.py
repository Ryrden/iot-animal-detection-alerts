from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from router import auth_router, metrics_router, detection_router

# Import the mqtt_service module
from service.mqtt_service import init_mqtt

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

# Initialize MQTT consumer when FastAPI starts
import logging
logger = logging.getLogger("mqtt_service")
logger.setLevel(logging.INFO)

@app.on_event("startup")
async def startup_event():
    logger.info("✅ Cliente MQTT iniciado")
    print("let's call init_mqtt()")
    init_mqtt()

@app.get("/test")
def root():
    return {"status": "FastAPI backend running!"}
