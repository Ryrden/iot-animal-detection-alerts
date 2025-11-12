import os
import json
import asyncio
import logging
from datetime import datetime
import paho.mqtt.client as mqtt
from aiolimiter import AsyncLimiter
from telegram.ext import Application
from telegram.error import RetryAfter, TimedOut
import httpx
from requests.auth import _basic_auth_str
from asyncio import run_coroutine_threadsafe
from prometheus_client import start_http_server, Counter, Gauge, Histogram

BACKEND_URL = os.getenv("BACKEND_URL", "http://backend:3333")
BACKEND_USER = os.getenv("BACKEND_USER", "admin")
BACKEND_PASS = os.getenv("BACKEND_PASS", "admin")

MQTT_BROKER = os.getenv("MQTT_BROKER", "mqtt-broker")
MQTT_PORT = int(os.getenv("MQTT_PORT", 5273))
MQTT_TOPIC = os.getenv("MQTT_TOPIC", "icmc/fauna/notifications")

TOKEN = os.getenv("TELEGRAM_TOKEN", "")
CHAT_ID = os.getenv("CHAT_ID", "-4921777834")

# Prometheus Metrics
telegram_messages_received = Counter("telegram_mqtt_notifications_received_total", "Notificações recebidas do MQTT")
telegram_messages_sent = Counter("telegram_messages_sent_total", "Mensagens enviadas ao Telegram com sucesso")
telegram_messages_failed = Counter("telegram_messages_failed_total", "Mensagens que falharam ao enviar")
telegram_send_latency = Histogram("telegram_send_latency_seconds", "Latência para enviar mensagem ao Telegram")
telegram_image_fetch_latency = Histogram("telegram_image_fetch_latency_seconds", "Latência para buscar imagem do backend")
telegram_queue_size = Gauge("telegram_queue_size", "Tamanho da fila de mensagens")
telegram_mqtt_connected = Gauge("telegram_mqtt_connected", "Status da conexão MQTT (1=conectado)")
telegram_retry_after_events = Counter("telegram_retry_after_events_total", "Eventos de flood control do Telegram")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("mqtt-telegram")

limiter = AsyncLimiter(10, 60)

message_queue = asyncio.Queue()

app = (Application.builder()
        .token(TOKEN)
        .read_timeout(30)
        .write_timeout(30)
        .build())

loop = asyncio.get_event_loop()

def format_caption(payload):
    timestamp = payload.get("timestamp")
    timestamp_obj = datetime.fromisoformat(timestamp)
    date = timestamp_obj.strftime("%d/%m/%Y")
    hour = timestamp_obj.strftime("%H:%M:%S")
    location = payload.get("location", "")
    detections = payload.get("objects", [])
    
    # Formata animais com confiança
    animals_info = []
    for detection in detections:
        label = detection.get('label', 'unknown')
        confidence = detection.get('confidence', 0.0)
        animals_info.append(f"{label} ({confidence:.1%})")
    
    animals_str = ", ".join(animals_info) if animals_info else "Nenhum animal detectado"
    
    caption = f"🐾 {animals_str}\n📅 {date}\n🕒 {hour}\n📍 {location}"
    
    return caption


async def fetch_image(image_key, max_retries = 3):
    headers = {
        "Authorization": _basic_auth_str(BACKEND_USER, BACKEND_PASS)
    }
    fetch_start = asyncio.get_event_loop().time()
    
    for attempt in range(1, max_retries + 1):
        try:
            async with httpx.AsyncClient(timeout=20) as client:
                url = f"{BACKEND_URL}/images/{image_key}"

                resp = await client.get(url, headers=headers)

                if resp.status_code == 404:
                    raise FileNotFoundError(f"Imagem {image_key} não encontrada no backend")
                resp.raise_for_status()

                data = resp.content
                if not data:
                    raise ValueError("Imagem recebida está vazia")

                telegram_image_fetch_latency.observe(asyncio.get_event_loop().time() - fetch_start)
                return data

        except Exception as e:
            logger.warning(f"⚠️ Tentativa {attempt} falhou para {image_key}: {e}")
            if attempt == max_retries:
                logger.error(f"❌ Não consegui obter '{image_key}' do backend")
                telegram_image_fetch_latency.observe(asyncio.get_event_loop().time() - fetch_start)
                return None
            await asyncio.sleep(2 * attempt)

    return None


async def send_message(payload):
    send_start = asyncio.get_event_loop().time()
    detections = payload.get("objects", [])
    detections_summary = ", ".join([f"{d.get('label', '?')}({d.get('confidence', 0):.2f})" for d in detections])
    logger.info(f"📨 [MQTT] Recebido: {len(detections)} detecção(ões) [{detections_summary}] - Frame: {payload.get('frame_id', '?')}")
    
    image_key = payload.get("image_url_raw")
    image_bytes = await fetch_image(image_key)
    if not image_bytes:
        logger.error(f"❌ Re-fetch falhou para msg, descartando mensagem.")
        telegram_messages_failed.inc()
        return
    
    caption = format_caption(payload)

    sent = False
    send_attempt = 0
    MAX_SEND_RETRIES = 5

    while not sent and send_attempt < MAX_SEND_RETRIES:
        send_attempt += 1
            
        try:
            async with limiter:
                await app.bot.send_photo(chat_id=CHAT_ID, photo=image_bytes, caption=caption)
            logger.info(f"✅ Mensagem enviada com sucesso para {CHAT_ID} - {detections_summary}")
            sent = True
            telegram_messages_sent.inc()
            telegram_send_latency.observe(asyncio.get_event_loop().time() - send_start)

        except TimedOut as e:
            logger.error("❌ Erro de time out")
            sent = True
            telegram_messages_failed.inc()

        except RetryAfter as e:
            wait_time = int(e.retry_after) + 1
            logger.warning(f"⚠️ Flood control: aguardando {wait_time}s...")
            telegram_retry_after_events.inc()
            await asyncio.sleep(wait_time)

        except Exception as e:
            logger.error(f"❌ Erro inesperado ao enviar msg:\n{e}")
            
            if "file must be non-empty" in str(e).lower():
                logger.info(f"🔁 Tentando re-obter a imagem do backend...")
                try:
                    image_bytes = await fetch_image(image_key)
                    if not image_bytes:
                        logger.error(f"❌ Re-fetch falhou, descartando mensagem.")
                        telegram_messages_failed.inc()
                        return
                except Exception as e_fetch:
                    logger.error(f"❌ Re-fetch falhou para msg: {e_fetch}. Aguardando 5s antes de retry.")
                    await asyncio.sleep(5)
            else:
                await asyncio.sleep(3)
    
    if not sent:
        logger.error(f"❌ Mensagem não enviada após {MAX_SEND_RETRIES} tentativas.")
        telegram_messages_failed.inc()


async def process_queue():
    while True:
        payload = await message_queue.get()
        telegram_queue_size.set(message_queue.qsize())

        await send_message(payload)

        message_queue.task_done()
        telegram_queue_size.set(message_queue.qsize())


def on_connect(client, userdata, flags, rc):
    print(f"MQTT conectado com código {rc}")
    if rc == 0:
        telegram_mqtt_connected.set(1)
        client.subscribe(MQTT_TOPIC)
        print("Subscribed to:", MQTT_TOPIC)
    else:
        telegram_mqtt_connected.set(0)
        print(f"Falha na conexão MQTT, código: {rc}")


def on_message(client, userdata, message):
    telegram_messages_received.inc()
    payload = json.loads(message.payload.decode())
    detections = payload.get("objects", [])
    det_count = len(detections)
    det_labels = [d.get('label', '?') for d in detections]
    logger.info(f"📬 [MQTT] Novo alerta: {det_count} detecção(ões) - {det_labels} - Frame: {payload.get('frame_id', '?')}")
    
    run_coroutine_threadsafe(message_queue.put(payload), loop)
    telegram_queue_size.set(message_queue.qsize())


mqtt_client = mqtt.Client()
mqtt_client.on_connect = on_connect
mqtt_client.on_message = on_message


def init_mqtt():
    mqtt_client.connect(MQTT_BROKER, MQTT_PORT, 60)
    mqtt_client.loop_start()
    print("Cliente MQTT iniciado")


if __name__ == "__main__":
    print("Inicializando serviço de alertas Telegram...")
    
    # Inicia servidor Prometheus na porta 8002
    start_http_server(8002)
    print("📊 Prometheus metrics server started on port 8002")
    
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