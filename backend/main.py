from fastapi import FastAPI, Response
from fastapi.middleware.cors import CORSMiddleware
import paho.mqtt.client as mqtt
import json
from minio import Minio
from minio.error import S3Error
from dotenv import load_dotenv
import os


# =======================
# FastAPI app setup
# =======================
app = FastAPI()


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://andromeda.lasdpc.icmc.usp.br:5173"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["Set-Cookie"],
)

# Load environment variables
load_dotenv()

MINIO_ENDPOINT = os.getenv("MINIO_ENDPOINT", "localhost:9000")
MINIO_ACCESS_KEY = os.getenv("MINIO_ROOT_USER", "")
MINIO_SECRET_KEY = os.getenv("MINIO_ROOT_PASSWORD", "")
MQTT_BROKER = os.getenv("MQTT_BROKER", "andromeda.lasdpc.icmc.usp.br")
MQTT_PORT = int(os.getenv("MQTT_PORT", 5273))
MQTT_TOPIC = os.getenv("MQTT_TOPIC", "icmc/fauna/detections")
MINIO_ENDPOINT = os.getenv("MINIO_ENDPOINT", "minio:9000")

# =======================
# MinIO client setup
# =======================
minio_client = Minio(
    MINIO_ENDPOINT,  # Docker service name
    access_key=MINIO_ACCESS_KEY,
    secret_key=MINIO_SECRET_KEY,
    secure=False,
)

BUCKET_NAME = "detections"

# Ensure bucket exists
if not minio_client.bucket_exists(BUCKET_NAME):
    minio_client.make_bucket(BUCKET_NAME)

# =======================
# MQTT Client Setup
# =======================

def on_connect(client, userdata, flags, rc):
    print(f"✅ MQTT connected with result code {rc}")
    client.subscribe(MQTT_TOPIC)
    print("topic name:::",MQTT_TOPIC)

def on_message(client, userdata, msg):
    print(f"📩 Received MQTT message on {msg.topic}")
    try:
        payload = json.loads(msg.payload.decode())
        print("Detection:", payload)
        # :todo to insert metadata into TimescaleDB here

    except Exception as e:
        print("⚠️ Failed to parse MQTT message:", e)

mqtt_client = mqtt.Client()
mqtt_client.on_connect = on_connect
mqtt_client.on_message = on_message
mqtt_client.connect(MQTT_BROKER, MQTT_PORT, 60)
mqtt_client.loop_start()

# =======================
# Routes
# =======================
@app.get("/")
def root():
    return {"status": "FastAPI backend running!"}

@app.get("/images/{image_id}")
def get_image(image_id: str):
    """Serve images stored in MinIO by frame_id"""
    try:
        response = minio_client.get_object(BUCKET_NAME, f"{image_id}.jpg")
        return Response(content=response.read(), media_type="image/jpeg")
    except S3Error as e:
        return {"error": f"Image {image_id} not found: {str(e)}"}
