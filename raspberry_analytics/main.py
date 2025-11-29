import time
import cv2
import json
import logging
from ultralytics import YOLO
import paho.mqtt.publish as publish
from minio import Minio
from datetime import datetime, timezone, timedelta
from collections import deque
import uuid
import io
import os
from threading import Thread, Lock, Event
from image_processing import face_detection_blur, annotate_image, is_blurry, is_too_dark, calculate_image_quality_score
from prometheus_client import start_http_server, Counter, Histogram, Gauge
import traceback
from http_frame_receiver import HTTPFrameReceiver

MODEL = "/app/models/" + os.getenv("DETECTION_MODEL", "yolov8m.pt")
SOURCE = os.getenv("VIDEO_SOURCE", "")
HTTP_RECEIVER_PORT = int(os.getenv("HTTP_RECEIVER_PORT", 7273))
RESOLUTION = "640x480"
INTERVAL = 1.0

MQTT_BROKER = os.getenv("MQTT_BROKER", "mqtt-broker")
MQTT_PORT = int(os.getenv("MQTT_PORT", 5273))
MQTT_TOPIC = os.getenv("MQTT_TOPIC", "icmc/fauna/detections")

MINIO_ENDPOINT = os.getenv("MINIO_ENDPOINT", "minio:9000")
MINIO_ROOT_USER = os.getenv("MINIO_ROOT_USER", "minioadmin")
MINIO_ROOT_PASSWORD = os.getenv("MINIO_ROOT_PASSWORD", "minioadmin123")
MINIO_BUCKET = os.getenv("MINIO_BUCKET", "detections") 

CAMERA_CODE = os.getenv("CAMERA_CODE", "CAM001")
CAMERA_LOCATION = os.getenv("CAMERA_LOCATION", "Jardim ICMC")
WEATHER_TEMPERATURE = float(os.getenv("WEATHER_TEMPERATURE", "25.0"))
WEATHER_CONDITION = os.getenv("WEATHER_CONDITION", "Ensolarado")

TRACK_EXPIRATION = 300.0
DUPLICATE_IOU_THRESHOLD = 0.7
DUPLICATE_TIME_WINDOW = 10.0
QUALITY_BUFFER_TIME = 5.0  # Acumula detecções por 5 segundos
MIN_QUALITY_SCORE = 0.0  # Score mínimo de qualidade para aceitar frame (0-100) - DESABILITADO
MAX_UPLOADS_PER_MOMENT = 2  # Envia apenas as 2 melhores fotos por momento

MIN_CONFIDENCE = 0.15  # MUITO reduzido para aceitar quase todos os objetos
BLUR_THRESHOLD = 20.0  # MUITO reduzido para aceitar quase todos os frames
DARK_THRESHOLD = 5  # MUITO reduzido para aceitar frames bem escuros

LOG_INTERVAL = 5.0  # Log de "sem detecções" a cada 5 segundos
CLEANUP_INTERVAL = 300.0  # Limpeza a cada 5 minutos

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

last_sent_tracks = {}
sent_track_ids = set()
buffered_track_ids = set()  # Track IDs que já estão no buffer aguardando upload
recent_detections = deque(maxlen=100)
detection_buffer = {}  # Agrupa detecções: {moment_key: [{"frame": ..., "detections": [...], "has_person": bool, "quality": score}, ...]}
track_lock = Lock()

frames_processed = Counter("fauna_frames_total", "Total de frames processados")
detections_total = Counter("fauna_detections_total", "Total de objetos detectados")
inference_latency = Histogram("fauna_inference_latency_seconds", "Latência da inferência YOLO")
uptime = Gauge("fauna_uptime_seconds", "Uptime do consumer em segundos")
precision_metric = Gauge("fauna_precision", "Precisão aproximada (proxy do F1)")
last_frame_time = Gauge("fauna_last_frame_timestamp", "Timestamp do último frame processado")
camera_status = Gauge("fauna_camera_status", "Status da câmera (1=ok, 0=erro)")
mqtt_status = Gauge("fauna_mqtt_status", "Status do MQTT (1=ok, 0=erro)")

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


def publish_with_retry(topic, payload, max_retries=3):
    for attempt in range(max_retries):
        try:
            publish.single(topic, json.dumps(payload),
                         hostname=MQTT_BROKER, port=MQTT_PORT, qos=1)
            mqtt_status.set(1)
            return True
        except Exception as e:
            logger.warning(f"⚠️ MQTT publish attempt {attempt+1}/{max_retries} failed: {e}")
            mqtt_status.set(0)
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)  # Exponential backoff
    return False


def upload_detection(frame, detections_to_send, has_person, minio_client, current_time):
    annotated = annotate_image(frame, detections_to_send)
    _, buffer = cv2.imencode(".jpg", annotated)
    image_bytes = buffer.tobytes()
    data_stream = io.BytesIO(image_bytes)

    if has_person:
        processed_stream = face_detection_blur(data_stream)
        processed_stream.seek(0)
        length = processed_stream.getbuffer().nbytes
        logger.info("👤 Face blur applied (person detected in frame)")
    else:
        data_stream.seek(0)
        processed_stream = data_stream
        length = len(image_bytes)

    frame_id = datetime.now(timezone(timedelta(hours=-3))).strftime("%Y%m%dT%H%M%SZ") + "_" + str(uuid.uuid4())[:8]
    file_name = f"{frame_id}.jpg"

    try:
        minio_client.put_object(
            bucket_name=MINIO_BUCKET,
            object_name=file_name,
            data=processed_stream,
            length=length,
            content_type="image/jpeg",
        )
        logger.info(f"📤 Uploaded {file_name} to MinIO bucket '{MINIO_BUCKET}'")

        payload = {
            "frame_id": frame_id,
            "timestamp": datetime.now(timezone(timedelta(hours=-3))).isoformat(),
            "objects": detections_to_send,
            "cam_ip": "10.0.2.17",
            "cam_id": 1,
            "code": CAMERA_CODE,
            "location": CAMERA_LOCATION,
            "weather": {
                "temperature": WEATHER_TEMPERATURE,
                "condition": WEATHER_CONDITION
            },
            "image_url_raw": file_name
        }

        if publish_with_retry(MQTT_TOPIC, payload):
            logger.info(f"📡 Published {len(detections_to_send)} detections to {MQTT_TOPIC}")
        else:
            logger.error(f"❌ Failed to publish after retries")

    except Exception as e:
        logger.error(f"❌ Upload/publish falhou: {e}")


def worker_loop(latest_frame_container, frame_lock, stop_event, minio_client, model, animal_classes):
    global last_sent_tracks, sent_track_ids, buffered_track_ids, track_lock, recent_detections, detection_buffer

    tracker_config = "bytetrack.yaml"
    last_upload_end = 0.0
    last_log_time = 0.0
    last_cleanup_time = time.time()

    while not stop_event.is_set():
        try:
            now = time.time()
            
            # Limpeza periódica do cache de IDs enviados
            if now - last_cleanup_time > CLEANUP_INTERVAL:
                with track_lock:
                    # Limpa sent_track_ids periodicamente para evitar crescimento infinito
                    if len(sent_track_ids) > 100:
                        sent_track_ids.clear()
                        logger.info("🧹 Cleared tracking cache")
                
                last_cleanup_time = now
            
            # Processa buffer de detecções - envia as MELHORES fotos após QUALITY_BUFFER_TIME
            with track_lock:
                expired_moments = []
                for moment_key, frames_list in detection_buffer.items():
                    # Verifica o tempo do primeiro frame do momento
                    if frames_list and now - frames_list[0]["first_seen"] >= QUALITY_BUFFER_TIME:
                        expired_moments.append(moment_key)
                
                for moment_key in expired_moments:
                    frames_list = detection_buffer.pop(moment_key)
                    
                    # Ordena por qualidade (maior primeiro) e pega os N melhores
                    frames_list.sort(key=lambda x: x["quality"], reverse=True)
                    best_frames = frames_list[:MAX_UPLOADS_PER_MOMENT]
                    
                    logger.info(f"⏰ Buffer expired for moment {moment_key}: "
                              f"{len(frames_list)} frames accumulated, uploading top {len(best_frames)}")
                    
                    # Envia cada uma das melhores fotos
                    for idx, frame_data in enumerate(best_frames, 1):
                        best_frame = frame_data["frame"]
                        all_detections = frame_data["detections"]
                        has_person = frame_data["has_person"]
                        quality = frame_data["quality"]
                        
                        logger.info(f"📤 Uploading #{idx}/{len(best_frames)}: "
                                  f"{len(all_detections)} detection(s), quality={quality:.1f}")
                        
                        upload_detection(
                            best_frame, all_detections, has_person, 
                            minio_client, now
                        )
                        
                        # Atualiza last_upload_end para respeitar o intervalo
                        last_upload_end = time.time()
                        
                        # Marca todos os track_ids como enviados E remove do buffer
                        for det in all_detections:
                            sent_track_ids.add(det["track_id"])
                            buffered_track_ids.discard(det["track_id"])  # Remove do buffer após enviar
                        
                        # Respeita o intervalo entre uploads sucessivos
                        if idx < len(best_frames):
                            time.sleep(INTERVAL)
            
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
            last_frame_time.set(time.time())

            start_inf = time.time()
            # Detecção + rastreamento (verbose=False desabilita logs do YOLO)
            results = model.track(frame_copy, persist=True, tracker=tracker_config, verbose=False)
            track_ids, bboxes, confs, clss = [], [], [], []
            inference_latency.observe(time.time() - start_inf)

            if results and results[0].boxes.id is not None:
                track_ids = results[0].boxes.id.int().cpu().tolist()
                bboxes = results[0].boxes.xyxy.cpu().tolist()
                confs = results[0].boxes.conf.cpu().tolist()
                clss = results[0].boxes.cls.int().cpu().tolist()

            detections_to_send = []
            has_person = False
            current_time = time.time()

            with track_lock:
                # Limpeza de IDs antigos
                if len(sent_track_ids) > 200:
                    sent_track_ids.clear()

                if is_blurry(frame_copy, BLUR_THRESHOLD) or is_too_dark(frame_copy, DARK_THRESHOLD):
                    current_time = time.time()
                    if current_time - last_log_time >= LOG_INTERVAL:
                        logger.info("🚫 Frame descartado por baixa qualidade (borrado ou escuro)")
                        last_log_time = current_time
                    continue

                # Loop sobre TODAS as detecções (incluindo person) para saber se tem pessoa no frame
                for track_id, bbox, conf, cls in zip(track_ids, bboxes, confs, clss):
                    label = results[0].names[cls]
                    
                    # Marca se tem pessoa (para blur)
                    if label == "person":
                        has_person = True
                        logger.debug(f"👤 Pessoa detectada no frame (ID={track_id})")
                        continue  # Não envia pessoa

                    if label not in animal_classes:
                        continue

                    if conf < MIN_CONFIDENCE:
                        logger.info(f"🚫 {label} descartado por confiança baixa: {conf:.2f} < {MIN_CONFIDENCE} (ID={track_id})")
                        continue
                    
                    # Verifica se já foi enviado OU já está no buffer aguardando
                    if track_id in sent_track_ids or track_id in buffered_track_ids:
                        logger.debug(f"⏭️ Track ID {track_id} ({label}) já processado/bufferizado, ignorando")
                        continue

                    # Fallback IoU: evita reenvio se mesmo label + bbox muito parecido
                    duplicate_spatial = any(
                        label == d["label"] 
                        and iou(bbox, d["bbox"]) > DUPLICATE_IOU_THRESHOLD 
                        and (current_time - d["time"]) < DUPLICATE_TIME_WINDOW
                        for d in recent_detections
                    )

                    if duplicate_spatial:
                        continue
                    
                    detections_to_send.append({
                        "track_id": track_id,
                        "label": label,
                        "confidence": conf,
                        "bbox": bbox
                    })
                    
                    # Marca como bufferizado para evitar duplicatas
                    buffered_track_ids.add(track_id)

                    recent_detections.append({
                        "label": label,
                        "bbox": bbox,
                        "time": current_time
                    })

            # Após processar TODAS as detecções deste frame, atualiza buffer agrupado  
            if detections_to_send:
                quality_score = calculate_image_quality_score(frame_copy)
                
                # Rejeita frames com qualidade muito baixa (borrados/estourados)
                if quality_score < MIN_QUALITY_SCORE:
                    current_time = time.time()
                    if current_time - last_log_time >= LOG_INTERVAL:
                        logger.info(f"🚫 Frame rejeitado por qualidade baixa: score={quality_score:.1f} < {MIN_QUALITY_SCORE}")
                        last_log_time = current_time
                    # Não adiciona ao buffer, mas continua processando
                    time.sleep(0.01)
                    continue
                
                # Cria chave única para este "momento" (agrupa detecções próximas no tempo - janelas de 5s)
                moment_key = int(current_time / QUALITY_BUFFER_TIME)
                
                # Adiciona frame à lista de frames deste momento
                frame_entry = {
                    "frame": frame_copy.copy(),
                    "quality": quality_score,
                    "first_seen": current_time,
                    "detections": detections_to_send.copy(),
                    "has_person": has_person
                }
                
                if moment_key not in detection_buffer:
                    detection_buffer[moment_key] = [frame_entry]
                    logger.info(f"🆕 New moment {moment_key}: {len(detections_to_send)} detection(s), quality={quality_score:.1f}")
                else:
                    detection_buffer[moment_key].append(frame_entry)
                    logger.debug(f"➕ Added frame to moment {moment_key}: quality={quality_score:.1f}, "
                               f"total frames={len(detection_buffer[moment_key])}")

            if detections_to_send:
                detections_total.inc(len(detections_to_send))

                # Proxy de precisão: média da confiança das detecções
                avg_conf = float(sum([float(b["confidence"]) for b in detections_to_send]) / len(detections_to_send))
                precision_metric.set(avg_conf)           
            # Nenhuma detecção nova
            else:
                current_time = time.time()
                if current_time - last_log_time >= LOG_INTERVAL:
                    logger.info("ℹ️ No new/updated detections to send, skipping upload")
                    last_log_time = current_time
                time.sleep(0.01)
                continue
            
        except Exception as e:
            logger.error(f"❌ Worker error: {e}")
            traceback.print_exc()
            time.sleep(1)  # Evita loop infinito em caso de erro contínuo
            continue


def main():
    animal_classes = ["bird", "cat", "dog"]

    model = YOLO(MODEL)
    width, height = map(int, RESOLUTION.split("x"))
    
    # Determine if we use HTTP receiver or cv2.VideoCapture
    use_http_receiver = not SOURCE or SOURCE == "http-receiver"
    
    if use_http_receiver:
        logger.info(f"🌐 Starting HTTP frame receiver on port {HTTP_RECEIVER_PORT}")
        frame_receiver = HTTPFrameReceiver(port=HTTP_RECEIVER_PORT)
        frame_receiver.start()
        time.sleep(2)  # Give server time to start
        camera_status.set(1)
        cap = None
    else:
        logger.info(f"📹 Opening video source: {SOURCE}")
        cap = cv2.VideoCapture(SOURCE)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)

        if not cap.isOpened():
            logger.error(f"❌ Could not open video source: {SOURCE}")
            camera_status.set(0)
            return
        
        camera_status.set(1)
        frame_receiver = None
    
    logger.info("Starting minio client")
    
    # MinIO client
    minio_client = Minio(
        endpoint=MINIO_ENDPOINT,
        access_key=MINIO_ROOT_USER,
        secret_key=MINIO_ROOT_PASSWORD,
        secure=False,
    )
    logger.info('MinIO client criado')
    logger.info(f'MINIO_BUCKET: {MINIO_BUCKET}')
    logger.info(f'bucket.exist? {minio_client.bucket_exists(bucket_name=MINIO_BUCKET)}')
    if not minio_client.bucket_exists(bucket_name=MINIO_BUCKET):
        minio_client.make_bucket(bucket_name=MINIO_BUCKET)

    if use_http_receiver:
        logger.info(f"✅ Running detection with HTTP frame receiver on port {HTTP_RECEIVER_PORT}")
    else:
        logger.info(f"✅ Running detection on source: {SOURCE}")
    
    latest_frame = [None]     
    frame_lock = Lock()
    stop_event = Event()

    worker = Thread(target=worker_loop, args=(latest_frame, frame_lock, stop_event, minio_client, model, animal_classes), daemon=True)
    worker.start()

    reconnect_attempts = 0
    MAX_RECONNECT_ATTEMPTS = 5

    if use_http_receiver:
        # HTTP receiver mode: poll for frames
        logger.info("📡 Waiting for frames via HTTP POST...")
        no_frame_warned = False
        
        while True:
            frame = frame_receiver.get_latest_frame()
            
            if frame is not None:
                camera_status.set(1)
                reconnect_attempts = 0
                no_frame_warned = False
                
                with frame_lock:
                    latest_frame[0] = frame
            else:
                if not no_frame_warned:
                    logger.warning("⏳ No frames received yet via HTTP POST...")
                    no_frame_warned = True
                camera_status.set(0)
            
            time.sleep(0.01)  # Poll at ~100Hz
    else:
        # Traditional cv2.VideoCapture mode
        while True:
            ret, frame = cap.read()
            
            if not ret:
                logger.warning("⚠️ Frame grab failed, attempting reconnect...")
                camera_status.set(0)
                cap.release()
                
                reconnect_attempts += 1
                if reconnect_attempts > MAX_RECONNECT_ATTEMPTS:
                    logger.error(f"❌ Max reconnection attempts ({MAX_RECONNECT_ATTEMPTS}) reached, exiting...")
                    break
                    
                time.sleep(5)
                cap = cv2.VideoCapture(SOURCE)
                cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
                cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
                
                if cap.isOpened():
                    logger.info("✅ Camera reconnected successfully")
                    camera_status.set(1)
                    reconnect_attempts = 0
                continue
            
            reconnect_attempts = 0
            camera_status.set(1)
            
            with frame_lock:
                latest_frame[0] = frame 

    stop_event.set()
    worker.join(timeout=INTERVAL)
    if cap:
        cap.release()
        cv2.destroyAllWindows()
    if frame_receiver:
        frame_receiver.stop()

if __name__ == "__main__":
    # Start Prometheus server on port 8000
    start_http_server(8000)

    # Thread pra uptime
    Thread(target=update_uptime, daemon=True).start()

    main()
