import os
import json
import time
from datetime import datetime
import paho.mqtt.client as mqtt
import paho.mqtt.publish as publish
from sqlalchemy.orm import Session
from uuid import uuid4

# Import your models and DB session
from db import SessionLocal, engine, Base
from models import Camera, Image, Capture

MQTT_BROKER = os.getenv("MQTT_BROKER", "mqtt-broker")
# MQTT_BROKER = os.getenv("MQTT_BROKER", "andromeda.lasdpc.icmc.usp.br")
MQTT_PORT = int(os.getenv("MQTT_PORT", 5273))
MQTT_TOPIC = os.getenv("MQTT_TOPIC", "icmc/fauna/detections")

# Ensure DB tables exist
Base.metadata.create_all(bind=engine)


def get_or_create_camera(session: Session, cam_ip: str):
    """
    Busca câmera pelo IP. Se não existir, cria com UUID e cam_code = NULL.
    """
    camera = session.query(Camera).filter_by(ip=cam_ip).first()
    if not camera:
        camera = Camera(id=uuid4(), ip=cam_ip, code=None)
        session.add(camera)
        session.commit()
        print(f"📷 Nova câmera inserida: {camera.id} ({camera.ip})")
    return camera


def create_image(session: Session, image_url_raw: str, image_id:str):
    image = Image(image_url_raw=image_url_raw, id=image_id)
    session.add(image)
    session.commit()
    print(f"🖼️ Image inserida: {image.id}")
    return image


def create_capture(session: Session, camera: Camera, image: Image, timestamp: str):
    captured_at = datetime.fromisoformat(timestamp)
    capture = Capture(camera_id=camera.id, image_id=image.id, captured_at=captured_at)
    session.add(capture)
    session.commit()
    print(f"📦 Capture inserida: {capture.id}")
    return capture


def on_connect(client, userdata, flags, rc):
    print(f"✅ MQTT conectado com código {rc}")
    client.subscribe(MQTT_TOPIC)
    print("📡 Subscribed to:", MQTT_TOPIC)


def on_message(client, userdata, msg):
    print(f"📩 Mensagem recebida no tópico {msg.topic}")
    session = SessionLocal()
    try:
        payload = json.loads(msg.payload.decode())
        print("Detection payload:", payload)

        # --- Camera ---
        cam_ip = payload.get("cam_ip", "0.0.0.0")
        camera = get_or_create_camera(session, cam_ip=cam_ip)

        # --- Image ---
        image_url_raw = payload.get("image_url_raw", "")
        image_id = payload.get("frame_id", "")
        image = create_image(session, image_url_raw=image_url_raw, image_id=image_id)

        # --- Capture ---
        timestamp = payload.get("timestamp", datetime.utcnow().isoformat())
        create_capture(session, camera=camera, image=image, timestamp=timestamp)


        # TODO -> Reprocessamento em caso de falha (Não tirar do tópico caso o objeto não seja inserido por completo || jogar em um tópico de reprocess)

        # Publish to Notifications topic 
        publish.single("icmc/fauna/notifications", json.dumps(payload), hostname=MQTT_BROKER, port=MQTT_PORT)

    except Exception as e:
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
    init_mqtt()
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("🛑 MQTT consumer stopped manualmente")
