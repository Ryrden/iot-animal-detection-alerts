import time
import cv2
import json
from ultralytics import YOLO
import paho.mqtt.publish as publish
from minio import Minio
from datetime import datetime, timezone, timedelta
from collections import deque
import uuid
import io
import os
from threading import Thread, Lock, Event
from image_processing import face_detection_blur, annotate_image, is_blurry, is_too_dark
from prometheus_client import start_http_server, Counter, Histogram, Gauge

MODEL = os.getenv("DETECTION_MODEL", "yolov8m.pt")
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

TRACK_EXPIRATION = 300.0
DUPLICATE_IOU_THRESHOLD = 0.7
DUPLICATE_TIME_WINDOW = 10.0

MIN_CONFIDENCE = 0.5 
BLUR_THRESHOLD = 80.0
DARK_THRESHOLD = 50

last_sent_tracks = {}
sent_track_ids = set()
recent_detections = deque(maxlen=100)
track_lock = Lock()

frames_processed = Counter("fauna_frames_total", "Total de frames processados")
detections_total = Counter("fauna_detections_total", "Total de objetos detectados")
inference_latency = Histogram("fauna_inference_latency_seconds", "Latência da inferência YOLO")
uptime = Gauge("fauna_uptime_seconds", "Uptime do consumer em segundos")
precision_metric = Gauge("fauna_precision", "Precisão aproximada (proxy do F1)")

start_time = time.time()

def update_uptime():
    while True:
        uptime.set(time.time() - start_time)
        time.sleep(5)

    
def iou(box1, box2):
    x1, y1, x2, y2 = box1
    x1p, y1p, x2p, y2p = box2
    xi1, yi1 = max(x1, x1p), max(y1, y1p)
    xi2, yi2 = min(x2, x2p), min(y2, y2p)
    inter_area = max(0, xi2 - xi1) * max(0, yi2 - yi1)
    box1_area = max(0, x2 - x1) * max(0, y2 - y1)
    box2_area = max(0, x2p - x1p) * max(0, y2p - y1p)
    union_area = box1_area + box2_area - inter_area
    return inter_area / union_area if union_area else 0.0


def worker_loop(latest_frame_container, frame_lock, stop_event, minio_client, model, animal_classes):
    global last_sent_tracks, sent_track_ids, track_lock, recent_detections

    tracker_config = "bytetrack.yaml"
    last_upload_end = 0.0

    while not stop_event.is_set():
        now = time.time()
        cooldown_until = last_upload_end + INTERVAL
        if now < cooldown_until:
            time.sleep(min(0.05, cooldown_until - now))
            continue

        # Captura o frame mais recente
        with frame_lock:
            frame = latest_frame_container[0]
            frame_copy = None if frame is None else frame.copy()

        if frame_copy is None:
            time.sleep(0.01)
            continue
        
        frames_processed.inc()

        start_inf = time.time()
        # Detecção + rastreamento
        results = model.track(frame_copy, persist=True, tracker=tracker_config)
        track_ids, bboxes, confs, clss = [], [], [], []
        inference_latency.observe(time.time() - start_inf)

        if results and results[0].boxes.id is not None:
            track_ids = results[0].boxes.id.int().cpu().tolist()
            bboxes = results[0].boxes.xyxy.cpu().tolist()
            confs = results[0].boxes.conf.cpu().tolist()
            clss = results[0].boxes.cls.int().cpu().tolist()

        detections_to_send = []
        current_time = time.time()

        with track_lock:
            # Limpeza de IDs antigos
            if len(sent_track_ids) > 200:
                sent_track_ids.clear()

            if is_blurry(frame_copy, BLUR_THRESHOLD) or is_too_dark(frame_copy, DARK_THRESHOLD):
                print("🚫 Frame descartado por baixa qualidade (borrado ou escuro)")
                continue

            # Loop sobre as detecções ativas
            for track_id, bbox, conf, cls in zip(track_ids, bboxes, confs, clss):
                label = results[0].names[cls]

                if label not in animal_classes:
                    continue

                if conf < MIN_CONFIDENCE:
                    print(f"⚠️ Ignorando {label} com confiança baixa ({conf:.2f})")
                    continue
                
                if track_id in sent_track_ids:
                    print(f"⏸ Skipping {label} ID={track_id}")
                    continue

                # Fallback IoU: evita reenvio se mesmo label + bbox muito parecido
                duplicate_spatial = any(
                    label == d["label"] 
                    and iou(bbox, d["bbox"]) > DUPLICATE_IOU_THRESHOLD 
                    and (current_time - d["time"]) < DUPLICATE_TIME_WINDOW
                    for d in recent_detections
                )

                if duplicate_spatial:
                    print(f"🔁 Ignoring duplicate by IoU: {label}")
                    continue
                
                detections_to_send.append({
                    "track_id": track_id,
                    "label": label,
                    "confidence": conf,
                    "bbox": bbox
                })
                sent_track_ids.add(track_id)

                recent_detections.append({
                    "label": label,
                    "bbox": bbox,
                    "time": current_time
                })

                print(f"🆕 Sending {label} ID={track_id}, conf={conf:.2f}")

        if detections_to_send:
            detections_total.inc(len(detections_to_send))

            # Proxy de precisão: média da confiança das detecções
            avg_conf = float(sum([float(b["confidence"]) for b in detections_to_send]) / len(detections_to_send))
            precision_metric.set(avg_conf)           
        # Nenhuma detecção nova
        else:
            print("ℹ️ No new/updated detections to send, skipping upload")
            time.sleep(0.01)
            continue

        # Anotação e upload
        annotated = annotate_image(frame_copy, detections_to_send)
        _, buffer = cv2.imencode(".jpg", annotated)
        image_bytes = buffer.tobytes()
        data_stream = io.BytesIO(image_bytes)

        processed_stream = face_detection_blur(data_stream)
        processed_stream.seek(0)
        length = processed_stream.getbuffer().nbytes

        frame_id = datetime.now(timezone(timedelta(hours=-3))).strftime("%Y%m%dT%H%M%SZ") + "_" + str(uuid.uuid4())[:8]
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
                "timestamp": datetime.now(timezone(timedelta(hours=-3))).isoformat(),
                "objects": detections_to_send,
                "cam_ip": "10.0.2.17",
                "cam_id": 1,
                "code": 0,
                "image_url_raw": file_name
            }

            publish.single(MQTT_TOPIC, json.dumps(payload),
                           hostname=MQTT_BROKER, port=MQTT_PORT, qos=1)
            print(f"📡 Published {len(detections_to_send)} detections to {MQTT_TOPIC}")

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
    # Start Prometheus server on port 8000
    start_http_server(8000)

    # Thread pra uptime
    Thread(target=update_uptime, daemon=True).start()

    main()
