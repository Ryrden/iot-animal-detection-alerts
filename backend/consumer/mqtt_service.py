import os
import json
import time
import paho.mqtt.client as mqtt

MQTT_BROKER = os.getenv("MQTT_BROKER", "andromeda.lasdpc.icmc.usp.br")
MQTT_PORT = int(os.getenv("MQTT_PORT", 5273))
MQTT_TOPIC = os.getenv("MQTT_TOPIC", "icmc/fauna/detections")

def on_connect(client, userdata, flags, rc):
    print(f"✅ MQTT conectado com código {rc}")
    client.subscribe(MQTT_TOPIC)
    print("📡 Subscribed to:", MQTT_TOPIC)

def on_message(client, userdata, msg):
    print(f"📩 Mensagem recebida no tópico {msg.topic}")
    try:
        payload = json.loads(msg.payload.decode())
        print("Detection:", payload)
        # TODO: insert into TimescaleDB
    except Exception as e:
        print("⚠️ Erro ao processar mensagem MQTT:", e)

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
        print("🛑 MQTT consumer stopped manually")
