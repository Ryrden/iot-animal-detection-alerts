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
from threading import Thread, Lock, Event
from image_processing import face_detection_blur, annotate_image

MODEL = "yolov8m.pt"
SOURCE = os.getenv("VIDEO_SOURCE", "")
RESOLUTION = "640x480"
INTERVAL = 1.0

MQTT_BROKER = os.getenv("MQTT_BROKER", "mqtt-broker")
MQTT_PORT = int(os.getenv("MQTT_PORT", 5273))
MQTT_TOPIC = os.getenv("MQTT_TOPIC", "icmc/fauna/detections")

MINIO_ENDPOINT = os.getenv("MINIO_ENDPOINT", "minio:9000")
MINIO_ROOT_USER = os.getenv("MINIO_ROOT_USER", "minioadmin")
MINIO_ROOT_PASSWORD = os.getenv("MINIO_ROOT_PASSWORD", "minioadmin123")
MINIO_BUCKET = os.getenv("MINIO_BUCKET", "detections")

def worker_loop(latest_frame_container, frame_lock, stop_event, minio_client, model, animal_classes):
    last_upload_end = 0.0  
    while not stop_event.is_set():
        now = time.time()
        cooldown_until = last_upload_end + INTERVAL
        if now < cooldown_until:
            time.sleep(min(0.05, cooldown_until - now))
            continue

        with frame_lock:
            frame = latest_frame_container[0]

            if frame is None:
                frame_copy = None
            else:
                frame_copy = frame.copy()

        if frame_copy is None:
            time.sleep(0.01)
            continue

        results = model(frame_copy)

        detections = []
        for box in results[0].boxes:
            label = results[0].names[int(box.cls)]
            if label in animal_classes:
                conf = float(box.conf)
                bbox = box.xyxy.tolist()[0]
                detections.append({"label": label, "confidence": conf, "bbox": bbox})

        if not detections:
            print("ℹ️ No detections, skipping upload")
            time.sleep(0.01)
            continue

        annotated = annotate_image(frame_copy, detections)
        _, buffer = cv2.imencode(".jpg", annotated)
        image_bytes = buffer.tobytes()
        data_stream = io.BytesIO(image_bytes)

        processed_stream = face_detection_blur(data_stream)
        processed_stream.seek(0)
        length = processed_stream.getbuffer().nbytes

        frame_id = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ") + "_" + str(uuid.uuid4())[:8]
        file_name = f"{frame_id}.jpg"

        try:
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
                "cam_ip": "10.0.2.17",
                "cam_id": 1,
                "code": 0,
                "image_url_raw": file_name
            }
            publish.single(MQTT_TOPIC, json.dumps(payload), hostname=MQTT_BROKER, port=MQTT_PORT)
            print(f"📡 Published detection metadata to {MQTT_TOPIC}")

        except Exception as e:
            print("❌ Upload/publish falhou:", e)

        last_upload_end = time.time()

def main():
    animal_classes = ["person", "bird", "cat", "dog", "horse", "sheep", 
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
    
    latest_frame = [None]     
    frame_lock = Lock()
    stop_event = Event()

    worker = Thread(target=worker_loop, args=(latest_frame, frame_lock, stop_event, minio_client, model, animal_classes), daemon=True)
    worker.start()

    while True:
        ret, frame = cap.read()
        
        if not ret:
            print("⚠️ Frame grab failed, exiting...")
            break

        with frame_lock:
            latest_frame[0] = frame 

    stop_event.set()
    worker.join(timeout=INTERVAL)
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
