from fastapi import FastAPI, Response
from fastapi.middleware.cors import CORSMiddleware
from minio import Minio
from minio.error import S3Error
from dotenv import load_dotenv

from app.services.minio_service import minio_client, BUCKET_NAME, init_minio
from app.services.mqtt_service import init_mqtt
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

# Load environment variables
load_dotenv()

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