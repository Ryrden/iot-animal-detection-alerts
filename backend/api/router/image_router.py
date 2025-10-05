from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import StreamingResponse
from service.auth_service import authenticate
from minio import Minio
from minio.error import S3Error
import io
import os

router = APIRouter(prefix="/images", tags=["Images"])

def get_minio_client():
    endpoint = os.getenv("MINIO_ENDPOINT", "minio:9000")
    access_key = os.getenv("MINIO_ROOT_USER", "minioadmin")
    secret_key = os.getenv("MINIO_ROOT_PASSWORD", "minioadmin")
    
    return Minio(
        endpoint,
        access_key=access_key,
        secret_key=secret_key,
        secure=False,
    )

@router.get("/{image_key}")
async def get_image(
    image_key: str,
    user=Depends(authenticate)
):
    try:
        minio_client = get_minio_client()
        bucket_name = os.getenv("MINIO_BUCKET", "detections")
        
        clean_key = image_key.lstrip("/")
        
        print(f"Fetching image: {clean_key} from bucket: {bucket_name}")
        
        response = minio_client.get_object(bucket_name, clean_key)
        
        image_data = response.read()
        
        image_stream = io.BytesIO(image_data)
        
        return StreamingResponse(
            image_stream, 
            media_type="image/jpeg",
            headers={
                "Cache-Control": "public, max-age=3600",
                "Access-Control-Allow-Origin": "*"
            }
        )
        
    except S3Error as e:
        print(f"S3Error: {e}")
        if e.code == "NoSuchKey":
            raise HTTPException(status_code=404, detail=f"Image not found: {clean_key}")
        raise HTTPException(status_code=500, detail="Error accessing image storage")
    except Exception as e:
        print(f"Unexpected error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")