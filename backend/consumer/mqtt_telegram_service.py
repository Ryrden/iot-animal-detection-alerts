import io
import os
import sys
import json
import time
import boto3
import asyncio
import logging
from datetime import datetime
import paho.mqtt.client as mqtt
from telegram.ext import Application

MQTT_BROKER = os.getenv("MQTT_BROKER", "mqtt-broker")
MQTT_PORT = int(os.getenv("MQTT_PORT", 5273))
MQTT_TOPIC = os.getenv("MQTT_TOPIC", "icmc/fauna/notifications")

MINIO_ENDPOINT = os.getenv("MINIO_ENDPOINT", "minio:9000")
MINIO_ACCESS_KEY = os.getenv("MINIO_ROOT_USER", "minioadmin")
MINIO_SECRET_KEY = os.getenv("MINIO_ROOT_PASSWORD", "minioadmin123")
MINIO_BUCKET = os.getenv("MINIO_BUCKET", "detections")

TOKEN = os.getenv("TELEGRAM_TOKEN", "")
CANAL = "@icmc_fauna_alertas"

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("mqtt-telegram")

app = Application.builder().token(TOKEN).build()

loop = asyncio.get_event_loop()

s3_client = boto3.client(
    "s3",
    endpoint_url=f"http://{MINIO_ENDPOINT}",
    aws_access_key_id=MINIO_ACCESS_KEY,
    aws_secret_access_key=MINIO_SECRET_KEY,
)


def on_connect(client, userdata, flags, rc):
    print(f"MQTT conectado com código {rc}")
    client.subscribe(MQTT_TOPIC)
    print("Subscribed to:", MQTT_TOPIC)

def format_caption(payload):
    timestamp = payload.get("timestamp")
    timestamp_obj = datetime.fromisoformat(timestamp)
    date = timestamp_obj.strftime("%d/%m/%Y")
    hour = timestamp_obj.strftime("%H:%M:%S")
    detections = payload.get("objects")
    location = payload.get("location", "")

    caption = f"📅  {date}\n🕒  {hour}\n📍  {location}"
    
    return caption

async def send_message(payload):
    logger.info(f"[MQTT] Recebido: {payload}")
    print(f"[MQTT] Recebido: {payload}")
    
    image_key = payload.get("image_url_raw")
    
    try:
        obj = s3_client.get_object(Bucket=MINIO_BUCKET, Key=image_key)
        image_bytes = io.BytesIO(obj["Body"].read())

        caption = format_caption(payload)

        await app.bot.send_photo(chat_id=CANAL, photo=image_bytes, caption=caption)

    except Exception as e:
        logger.error(f"Erro ao buscar imagem no MinIO: {e}")


def on_message(client, userdata, message):
    payload = json.loads(message.payload.decode())
    logger.info(f"Alert payload: {payload}")
    
    loop.call_soon_threadsafe(asyncio.create_task, send_message(payload))

    time.sleep(5) 


mqtt_client = mqtt.Client()
mqtt_client.on_connect = on_connect
mqtt_client.on_message = on_message


def init_mqtt():
    mqtt_client.connect(MQTT_BROKER, MQTT_PORT, 60)
    mqtt_client.loop_start()
    print("Cliente MQTT iniciado")


if __name__ == "__main__":
    print("Inicializando serviço de alertas Telegram...")
    init_mqtt()

    try:
        loop.run_forever()
    except KeyboardInterrupt:
        print("MQTT consumer stopped manually")
    except Exception:
        print("Caught an Exception, something went wrong...")
    finally:
        print("Disconnecting from the MQTT broker")
        mqtt_client.disconnect()