import os
import json
import time
from datetime import datetime
import paho.mqtt.client as mqtt
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from uuid import uuid4
from prometheus_client import start_http_server, Counter, Gauge, Histogram

# Import your models and DB session
from db import SessionLocal, engine, Base
from models import Camera, Image, Capture, Detection, Species

MQTT_BROKER = os.getenv("MQTT_BROKER", "mqtt-broker")
# MQTT_BROKER = os.getenv("MQTT_BROKER", "andromeda.lasdpc.icmc.usp.br")
MQTT_PORT = int(os.getenv("MQTT_PORT", 5273))
MQTT_TOPIC = os.getenv("MQTT_TOPIC", "icmc/fauna/detections")

# Prometheus Metrics
messages_received = Counter("consumer_mqtt_messages_received_total", "Total de mensagens MQTT recebidas")
messages_processed = Counter("consumer_mqtt_messages_processed_total", "Mensagens processadas com sucesso")
messages_failed = Counter("consumer_mqtt_messages_failed_total", "Mensagens que falharam ao processar")
db_inserts = Counter("consumer_db_inserts_total", "Inserções no banco de dados", ["table"])
processing_latency = Histogram("consumer_processing_latency_seconds", "Tempo para processar mensagem MQTT")
last_message_time = Gauge("consumer_last_message_timestamp", "Timestamp da última mensagem recebida")
mqtt_connected = Gauge("consumer_mqtt_connected", "Status da conexão MQTT (1=conectado, 0=desconectado)")
detections_by_species = Counter("consumer_detections_by_species_total", "Total de detecções por espécie", ["species"])
notifications_published = Counter("consumer_notifications_published_total", "Notificações publicadas no tópico")

# Ensure DB tables exist
Base.metadata.create_all(bind=engine)


def get_or_create_camera(session: Session, cam_ip: str, code: str = None):
    """
    Busca câmera pelo IP. Se não existir, cria com UUID e code.
    Se existir mas code mudou, atualiza.
    """
    camera = session.query(Camera).filter_by(ip=cam_ip).first()
    if not camera:
        camera = Camera(id=uuid4(), ip=cam_ip, code=code)
        session.add(camera)
        session.commit()
        db_inserts.labels(table="camera").inc()
        print(f"📷 Nova câmera inserida: {camera.id} ({camera.ip}, code={code})")
    elif code and camera.code != code:
        camera.code = code
        session.commit()
        print(f"📷 Câmera atualizada: {camera.id} code={code}")
    return camera


def create_image(session: Session, image_url_raw: str):
    # Use the filename as the image ID (this matches what's stored in MinIO)
    image = Image(id=image_url_raw, image_url_raw=image_url_raw)
    session.add(image)
    session.commit()
    db_inserts.labels(table="image").inc()
    print(f"🖼️ Image inserida: {image.id}")
    return image


def create_capture(session: Session, camera: Camera, image: Image, timestamp: str, location: str = None, weather_data: dict = None):
    captured_at = datetime.fromisoformat(timestamp)
    
    # Extrai dados de clima
    weather_condition = None
    temperature = None
    if weather_data:
        temperature = weather_data.get("temperature")
        weather_condition = weather_data.get("condition")
    
    capture = Capture(
        camera_id=camera.id, 
        image_id=image.id, 
        captured_at=captured_at,
        location=location,
        weather=weather_condition,
        temperature=temperature
    )
    session.add(capture)
    session.commit()
    db_inserts.labels(table="capture").inc()
    print(f"📦 Capture inserida: {capture.id} (location={location}, temp={temperature}°C, weather={weather_condition})")
    return capture


def get_or_create_species(session: Session, label:str):
    species = session.query(Species).filter_by(label=label).first()
    if not species:
        species = Species(label=label)
        session.add(species)
        session.commit()
        db_inserts.labels(table="species").inc()
        print(f"🦋 Nova espécie inserida: {species.label}")
    return species


def create_detection(session: Session, species:Species, capture: Capture, confidence:float, bbox:list[float]):
    # Format bbox as PostgreSQL BOX type: ((x1,y1),(x2,y2))
    bbox_string = f"(({bbox[0]},{bbox[1]}),({bbox[2]},{bbox[3]}))"
    detection = Detection(species_label=species.label, capture_id=capture.id, confidence=confidence, bbox=bbox_string)
    session.add(detection)
    session.commit()
    db_inserts.labels(table="detection").inc()
    detections_by_species.labels(species=species.label).inc()
    print(f"📦 Detection inserida: {detection.id}")
    return detection


def on_connect(client, userdata, flags, rc):
    print(f"✅ MQTT conectado com código {rc}")
    if rc == 0:
        mqtt_connected.set(1)
        client.subscribe(MQTT_TOPIC)
        print("📡 Subscribed to:", MQTT_TOPIC)
    else:
        mqtt_connected.set(0)
        print(f"❌ Falha na conexão MQTT, código: {rc}")


def on_message(client, userdata, msg):
    messages_received.inc()
    last_message_time.set(time.time())
    
    print(f"📩 Mensagem recebida no tópico {msg.topic}")
    session = SessionLocal()
    start_time = time.time()
    
    try:
        payload = json.loads(msg.payload.decode())
        print("Detection payload:", payload)

        # --- Camera ---
        cam_ip = payload.get("cam_ip", "0.0.0.0")
        cam_code = payload.get("code")
        camera = get_or_create_camera(session, cam_ip=cam_ip, code=str(cam_code) if cam_code is not None else None)

        # --- Image ---
        image_url_raw = payload.get("image_url_raw", "")
        image = create_image(session, image_url_raw=image_url_raw)

        # --- Capture ---
        timestamp = payload.get("timestamp", datetime.utcnow().isoformat())
        # Extrai localização do payload ou usa IP como fallback
        location = payload.get("location") or f"Camera {cam_ip}"
        # Extrai dados de clima do payload
        weather_data = payload.get("weather")
        capture = create_capture(session, camera=camera, image=image, timestamp=timestamp, location=location, weather_data=weather_data)

        detections = payload.get("objects",[])
        
        for obj in detections:
            # --- Species ---
            label = obj.get("label")
            if label != "person":
                species = get_or_create_species(session, label=label)   

                # --- Detection ---
                confidence = obj.get("confidence")
                bbox = obj.get("bbox")
                create_detection(session, species=species, capture=capture, confidence=confidence, bbox=bbox)

        # TODO -> Reprocessamento em caso de falha (Não tirar do tópico caso o objeto não seja inserido por completo || jogar em um tópico de reprocess)

        # Publish to Notifications topic 
        client.publish("icmc/fauna/notifications", json.dumps(payload), 2)
        notifications_published.inc()
        
        messages_processed.inc()
        processing_latency.observe(time.time() - start_time)

    except json.JSONDecodeError as e:
        messages_failed.inc()
        print("⚠️ Erro ao decodificar JSON do payload")
    except SQLAlchemyError as e:
        messages_failed.inc()
        print("⚠️ Erro de banco de dados:", e)
        session.rollback()
    except Exception as e:
        messages_failed.inc()
        print("⚠️ Erro ao processar mensagem MQTT:", e)
        session.rollback()
    finally:
        session.close()


mqtt_client = mqtt.Client()
mqtt_client.on_connect = on_connect
mqtt_client.on_message = on_message


def init_mqtt():
    mqtt_client.connect(MQTT_BROKER, MQTT_PORT, 60)
    mqtt_client.loop_start()
    print("✅ Cliente MQTT iniciado")


if __name__ == "__main__":
    print("🚀 Starting MQTT consumer...")
    # Inicia servidor Prometheus na porta 8001
    start_http_server(8001)
    print("📊 Prometheus metrics server started on port 8001")
    
    init_mqtt()
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("🛑 MQTT consumer stopped manualmente")
