import io
import os
import json
import boto3
import asyncio
import logging
from datetime import datetime
import paho.mqtt.client as mqtt
from aiolimiter import AsyncLimiter
from telegram.ext import Application
from telegram.error import RetryAfter
from asyncio import run_coroutine_threadsafe

MQTT_BROKER = os.getenv("MQTT_BROKER", "mqtt-broker")
MQTT_PORT = int(os.getenv("MQTT_PORT", 5273))
MQTT_TOPIC = os.getenv("MQTT_TOPIC", "icmc/fauna/notifications")

MINIO_ENDPOINT = os.getenv("MINIO_ENDPOINT", "minio:9000")
MINIO_ACCESS_KEY = os.getenv("MINIO_ROOT_USER", "minioadmin")
MINIO_SECRET_KEY = os.getenv("MINIO_ROOT_PASSWORD", "minioadmin123")
MINIO_BUCKET = os.getenv("MINIO_BUCKET", "detections")

TOKEN = os.getenv("TELEGRAM_TOKEN", "")
CHAT_ID = os.getenv("CHAT_ID", "-4921777834")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("mqtt-telegram")

limiter = AsyncLimiter(10, 60)

message_queue = asyncio.Queue()

app = Application.builder().token(TOKEN).build()

loop = asyncio.get_event_loop()

s3_client = boto3.client(
    "s3",
    endpoint_url=f"http://{MINIO_ENDPOINT}",
    aws_access_key_id=MINIO_ACCESS_KEY,
    aws_secret_access_key=MINIO_SECRET_KEY,
)


async def fetch_image_minio(image_key, max_retries=3):
    for attempt in range(1, max_retries + 1):
        try:
            obj = await asyncio.to_thread(
                s3_client.get_object,
                Bucket=MINIO_BUCKET,
                Key=image_key
            )
            data = obj["Body"].read()
            if not data:
                raise ValueError("S3 object is empty")
            return data
        except Exception as e:
            logger.warning(f"S3 fetch attempt {attempt} failed for {image_key}: {e}")
            if attempt == max_retries:
                logger.error(f"❌ O objeto '{image_key}' não existe no MinIO.")
                return None
            await asyncio.sleep(2 * attempt)
    return None


def format_caption(payload):
    timestamp = payload.get("timestamp")
    timestamp_obj = datetime.fromisoformat(timestamp)
    date = timestamp_obj.strftime("%d/%m/%Y")
    hour = timestamp_obj.strftime("%H:%M:%S")
    detections = payload.get("objects")
    location = payload.get("location", "")

    caption = f"📅  {date}\n🕒  {hour}\n📍  {location}"
    
    return caption


async def process_queue():
    while True:
        payload = await message_queue.get()

        await send_message(payload)

        message_queue.task_done()


async def send_message(payload):
    logger.info(f"📨 [MQTT] Recebido: {payload}")
    
    image_key = payload.get("image_url_raw")
    image_data = await fetch_image_minio(image_key)
    if not image_data:
        logger.error(f"❌ Re-fetch falhou para msg, descartando mensagem.")
        return
    
    caption = format_caption(payload)

    sent = False
    send_attempt = 0
    MAX_SEND_RETRIES = 5

    while not sent and send_attempt < MAX_SEND_RETRIES:
        send_attempt += 1
        image_bytes  = io.BytesIO(image_data) 
            
        try:
            async with limiter:
                await app.bot.send_photo(chat_id=CHAT_ID, photo=image_bytes, caption=caption)
            logger.info(f"✅ Mensagem enviada com sucesso.")
            sent = True

        except RetryAfter as e:
            wait_time = int(e.retry_after) + 1
            logger.warning(f"⚠️ Flood control: aguardando {wait_time}s...")
            await asyncio.sleep(wait_time)

        except Exception as e:
            logger.error(f"❌ Erro inesperado ao enviar msg:\n{e}")
            
            if "file must be non-empty" in str(e).lower():
                logger.info(f"🔁 Tentando re-obter a imagem do S3...")
                try:
                    image_data = await fetch_image_minio(image_key)
                    if not image_data:
                        logger.error(f"❌ Re-fetch falhou, descartando mensagem.")
                        return
                except Exception as e_fetch:
                    logger.error(f"❌ Re-fetch falhou para msg: {e_fetch}. Aguardando 5s antes de retry.")
                    await asyncio.sleep(5)
            else:
                await asyncio.sleep(3)
    
    if not sent:
        logger.error(f"❌ Mensagem não enviada após {MAX_SEND_RETRIES} tentativas.")
        


def on_connect(client, userdata, flags, rc):
    print(f"MQTT conectado com código {rc}")
    client.subscribe(MQTT_TOPIC)
    print("Subscribed to:", MQTT_TOPIC)


def on_message(client, userdata, message):
    payload = json.loads(message.payload.decode())
    logger.info(f"📨 Alert payload: {payload}")
    
    run_coroutine_threadsafe(message_queue.put(payload), loop)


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

    loop.create_task(process_queue())

    try:
        loop.run_forever()
    except KeyboardInterrupt:
        print("MQTT consumer stopped manually")
    except Exception:
        print("Caught an Exception, something went wrong...")
    finally:
        print("Disconnecting from the MQTT broker")
        mqtt_client.disconnect()