import time
import argparse
import cv2
import json
from ultralytics import YOLO
import paho.mqtt.publish as publish
from minio import Minio
from datetime import datetime
import uuid
import io
import os
from image_processing import face_detection_blur, annotate_image

MODEL = "yolov8m.pt"
SOURCE = os.getenv("VIDEO_SOURCE", "")
RESOLUTION = "640x480"
INTERVAL = 2.0

MQTT_BROKER = os.getenv("MQTT_BROKER", "mqtt-broker")
MQTT_PORT = int(os.getenv("MQTT_PORT", 5273))
MQTT_TOPIC = os.getenv("MQTT_TOPIC", "icmc/fauna/detections")

MINIO_ENDPOINT = os.getenv("MINIO_ENDPOINT", "minio:9000")
MINIO_ROOT_USER = os.getenv("MINIO_ROOT_USER", "minioadmin")
MINIO_ROOT_PASSWORD = os.getenv("MINIO_ROOT_PASSWORD", "minioadmin123")
MINIO_BUCKET = os.getenv("MINIO_BUCKET", "detections")


def main():
    animal_classes = ["bird", "cat", "dog", "horse", "sheep", 
                  "cow", "elephant", "bear", "zebra", "giraffe"]

    model = YOLO(MODEL)
    width, height = map(int, RESOLUTION.split("x"))
    
    print("I'll try to open the videosource")
    cap = cv2.VideoCapture(SOURCE)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)

    if not cap.isOpened():
        print(f"❌ Could not open video source: {SOURCE}")
        return
    print("Starting minio client")
    
    # MinIO client
    minio_client = Minio(
        MINIO_ENDPOINT,
        access_key=MINIO_ROOT_USER,
        secret_key=MINIO_ROOT_PASSWORD,
        secure=False,
    )
    print('MinIO client criado')
    print('MINIO_BUCKET', MINIO_BUCKET)
    print('bucket.exist?', minio_client.bucket_exists(MINIO_BUCKET))
    if not minio_client.bucket_exists(MINIO_BUCKET):
        minio_client.make_bucket(MINIO_BUCKET)

    print(f"✅ Running detection on source: {SOURCE}")
    last_time = 0

    while True:
        ret, frame = cap.read()
        
        if not ret:
            print("⚠️ Frame grab failed, exiting...")
            break

        current_time = time.time()
        if current_time - last_time >= INTERVAL:
            last_time = current_time

            results = model(frame)
            
            if results[0].boxes.shape[0] > 0:
                # Prepare detection metadata
                detections = []
                for box in results[0].boxes:
                    label = results[0].names[int(box.cls)]
                    if label in animal_classes:
                        conf = float(box.conf)
                        bbox = box.xyxy.tolist()[0]
                        detections.append({
                            "label": label,
                            "confidence": conf,
                            "bbox": bbox
                        })
                if len(detections) == 0:
                    print("ℹ️ No detections, skipping upload")
                    continue

                annotated = annotate_image(frame, detections)
                
                # Generate frame_id
                frame_id = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ") + "_" + str(uuid.uuid4())[:8]
                file_name = f"{frame_id}.jpg"

                # Save image to MinIO
                _, buffer = cv2.imencode(".jpg", annotated)
                image_bytes = buffer.tobytes()
                data_stream = io.BytesIO(image_bytes)

                processed_stream = face_detection_blur(data_stream)
                length = processed_stream.getbuffer().nbytes

                minio_client.put_object(
                    MINIO_BUCKET,
                    file_name,
                    data=processed_stream,
                    length=length,
                    content_type="image/jpeg",
                )
                print(f"📤 Uploaded {file_name} to MinIO bucket '{MINIO_BUCKET}'")

                

                payload = {
                    "frame_id": frame_id,
                    "timestamp": datetime.utcnow().isoformat(),
                    "objects": detections,
                    "cam_ip": "10.0.2.17",   # temporary, gotta get it from ESP32
                    "cam_id": 1,
                    "code": 0, # may be removed
                    "image_url_raw": f"{file_name}"   
                }
                
                
                # Publish to MQTT
                publish.single(MQTT_TOPIC, json.dumps(payload), hostname=MQTT_BROKER, port=MQTT_PORT)
                print(f"📡 Published detection metadata to {MQTT_TOPIC}")
            else:
                print("ℹ️ No detections, skipping upload")

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
