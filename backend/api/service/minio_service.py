import os
from minio import Minio
from minio.error import S3Error

MINIO_ACCESS_KEY = os.getenv("MINIO_ROOT_USER", "")
MINIO_SECRET_KEY = os.getenv("MINIO_ROOT_PASSWORD", "")
MINIO_ENDPOINT = os.getenv("MINIO_ENDPOINT", "minio:9000")
BUCKET_NAME = os.getenv("MINIO_BUCKET", "detections")

minio_client = Minio(
    endpoint=MINIO_ENDPOINT,
    access_key=MINIO_ACCESS_KEY,
    secret_key=MINIO_SECRET_KEY,
    secure=False,
)

def ensure_bucket():
    if not minio_client.bucket_exists(bucket_name=BUCKET_NAME):
        minio_client.make_bucket(bucket_name=BUCKET_NAME)

def init_minio():
    try:
        ensure_bucket()
        print(f"✅ MinIO bucket '{BUCKET_NAME}' disponível")
    except S3Error as e:
        print(f"⚠️ Erro ao inicializar MinIO: {e}")
